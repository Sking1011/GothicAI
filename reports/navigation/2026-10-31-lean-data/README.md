# Compact navigation records and load check BC

Date: 2026-10-31. Branch: `codex/nav-lean-data`.

All current v5, **939  906 800 decisions**, is converted to standard XZ/LZMA2 once without changing the original flow NAVDEMO. Records decreased ** 4,091 -fold**, along with metadata — ** 4,055 -fold**. On 50 episodes of each case, tensors, CPU-loss of the same era and model/optimizer states matched by bit.

**Bottom line: BC4/DAgger3 standard uses prepare → local NPZ cache; direct parallel entrance is only an option, default workers=0.** The latest measurement on 200 v5 with a constant pool and preload through the eras gave **103,242 → 127,700 epochal (+23,690%)**: the 20% threshold is not met. At 20, the paths are almost equal: **2512,458 → 2558,409 with**, the difference in **45,951 with / 1,829%** taking into account the prepare of the old path and the index of the new one. Prepare from XZ tested 50+50:all NPZ and index.json it's a bit of a match  v5 **−2,610%**, v4 **+1,520%** to gzip, both within the +20%. The compression objective is achieved without loss; remove a separate prepare or accelerate it to 5 times failed. According to the agreed rule, the rollback is saved, no new measurements are planned.

## All v5: Before and after size

| Object | Do, byte | After, byte | Reduce |
|---|---:|---:|---:|
| All right `samples.bin.gz` → `samples.bin.xz` | 15 126 816 477 | 3 697 140 500 | 4,091491× |
| Records + `episode.json` | 15 170 386 379 | 3 741 419 833 | 4,054714× |
| Metadata separately | 43 569 902 | 44 279 333 | added storage hashes and tag counters |
| Bytes of decision records | 16681,536 | 4077,129 | 4,091× |

This is the result of **all 939 episodes**, including failed attempts, not just 700 suitable for the train.  170 418 581 248 bytes of unpacked stream are verified, including the 32 byte header of each episode. Re-used results in conversion: 0; six-stream conversion time – 3048,924 s

The size of the original case with all diagnostic traces on frozen metadata - 18 277 406 376 byte. The table compares the same NAVDEMO records and their metadata; `actions.txt`, `trajectory.txt` other diagnostic files remain in the original case and are not included in the size of the new training copy. They were not removed or transformed.

- Original v5: `/mnt/shared/gothic-ai/nav-demos-v5/recordings`.
- New v5: `/mnt/shared/gothic-ai/nav-lean-data/corpus-v5`.
- Original v4: `/mnt/shared/gothic-ai/archive/nav-demos-v4-20261029`.
-  XZ Test Sample v4: `/mnt/shared/gothic-ai/nav-lean-data/parity-v4`, 50 Episodes. Full migration v4 not performed: for the purpose of v5 it is not needed, but the best test factor v4 was 2,865×.
- **Original files not deleted. Their removal is decided by the user.**

## What's changed

[`nav_lean_data.py`](../../../scripts/nav_lean_data.py) records standard XZ with LZMA2 preset 6: the former NAVDEMO header and all previous record bytes.  NAVDEMO 1–3 versions, field types and sensor quantization do not change. Before each episode is published, the hash of the original gzip, the hash of the new XZ and the SHA-256 of the fully recovered stream are checked. Episode publishes by renaming temporary folder after checking; the completed result can be reused after checking the hashes.

 `episode.json` has `navdemo_storage` and `nav_bc_stats` with class numbers, action changes and available detour goals added to the copy. No new training manifest is created: the old frozen manifest and its sequence are used.

[`nav_demos.py`](../../../scripts/nav_demos.py) reads gzip and XZ. When reading a folder, he prefers `samples.bin.xz`; the clear path to gzip keeps the old reading alive.  BC4 is preparing NPZ from a full XZ v5 to its own `$task/cache`; DAgger3 using `$task/hd-cache` again and the former complete cohort v4 (completely v4 was not converted  prepare reads gzip or XZ, if any). Cash is removed at phase exit. [Direct entrance](../../../scripts/nav_bc_train.py) `train --source ROOT --manifest FILE --input-variant hd-familiar` experimented; processes - an explicit option `--loader-workers 4|8 --loader-prefetch 1|2|3`, default workers=0. Total encoder retains the previous `_pack → unpack_cached`, auxiliary, rounding fp16, episode order and cycle BC.

The engine continues to record the previous gzip; sealing of the existing body is performed once offline. The behavior of politics, teachers, memory and eyes, the format of the live track and the `origin/codex/nav-dagger4` branch did not change. `navdemos.cpp` unedited.

## The initial size of each field

Profile before change: v4 — 5 episodes / 3260 decisions v5 — 6 / 4103, one episode of each family;  v5 has a nonzero familiar (3604 sampling solution). Here's v4/v5 -- body versions NAVDEMO v2 / 3 memory and NAVDEMO v3 / 4 memory, respectively.  v4: 173 838 bytes without compression, v5: 187 934. The memory is occupied by 169 152 (97,30%) and 183 248 (97,51%) bytes; eye - 4522, other fields — 164.

In the last two columns, each field is separately compressed by gzip level 1 by episode, then the size is divided by the number of solutions. This is a measurement of the field compressibility, **nonadditive** of the original gzip: the common vocabulary of the source stream crosses the fields. The new XZ retains all fields, so their uncompressed dimensions are the same after conversion.

| Field | Raw v4, B/decision | Raw v5, B/decision | Separate gzip1 v4, B/solution | Separate gzip1 v5, B/solution |
|---|---:|---:|---:|---:|
| `time_ms` | 8 | 8 | 2,17 | 2,17 |
| `position_cm` | 12 | 12 | 9,31 | 8,52 |
| `body_yaw_deg` | 4 | 4 | 0,58 | 0,63 |
| `body.velocity_cm_s` | 12 | 12 | 9,41 | 8,46 |
| `body.flags` | 5 | 5 | 0,07 | 0,07 |
| `body.ground_normal` | 12 | 12 | 2,17 | 2,34 |
| `body.ground_slope_deg` | 4 | 4 | 0,36 | 0,42 |
| `body.head_yaw_deg` | 4 | 4 | 1,90 | 2,57 |
| `body.head_pitch_deg` | 4 | 4 | 3,37 | 3,34 |
| `roads.carrot_direction` | 12 | 12 | 10,02 | 10,43 |
| `roads.carrot_distance_cm` | 4 | 4 | 3,33 | 3,52 |
| `roads.goal_direction` | 12 | 12 | 11,04 | 10,78 |
| `roads.goal_distance_cm` | 4 | 4 | 3,59 | 3,61 |
| `roads.remaining_known_cm` | 4 | 4 | 0,56 | 0,55 |
| `roads.beyond_known` | 1 | 1 | 0,04 | 0,04 |
| `previous_keys.forward` | 4 | 4 | 0,22 | 0,27 |
| `previous_keys.strafe` | 4 | 4 | 0,10 | 0,15 |
| `previous_keys.turn` | 4 | 4 | 0,39 | 0,49 |
| `previous_keys.head_yaw_deg` | 4 | 4 | 0,06 | 0,06 |
| `previous_keys.head_pitch_deg` | 4 | 4 | 0,06 | 0,06 |
| `previous_keys.walk` | 1 | 1 | 0,07 | 0,08 |
| `previous_keys.jump` | 1 | 1 | 0,04 | 0,04 |
| `previous_keys.climb` | 1 | 1 | 0,04 | 0,04 |
| `keys.forward` | 4 | 4 | 0,22 | 0,27 |
| `keys.strafe` | 4 | 4 | 0,10 | 0,15 |
| `keys.turn` | 4 | 4 | 0,39 | 0,49 |
| `keys.head_yaw_deg` | 4 | 4 | 0,06 | 0,06 |
| `keys.head_pitch_deg` | 4 | 4 | 0,06 | 0,06 |
| `keys.walk` | 1 | 1 | 0,07 | 0,08 |
| `keys.jump` | 1 | 1 | 0,05 | 0,04 |
| `keys.climb` | 1 | 1 | 0,04 | 0,04 |
| `eye.distance_cm` | 952 | 952 | 702,56 | 689,23 |
| `eye.kind` | 238 | 238 | 28,06 | 24,46 |
| `eye.normal_y` | 952 | 952 | 147,77 | 125,76 |
| `eye.age_ms` | 952 | 952 | 4,21 | 4,20 |
| `eye.near_age_ms` | 952 | 952 | 4,21 | 4,20 |
| `eye.complete` | 238 | 238 | 18,07 | 13,86 |
| `eye.hit` | 238 | 238 | 21,69 | 17,45 |
| `memory_near.channels.confidence` | 4 096 | 4 096 | 1389,37 | 846,31 |
| `memory_near.channels.free` | 4 096 | 4 096 | 1388,68 | 844,93 |
| `memory_near.channels.wall` | 4 096 | 4 096 | 343,40 | 214,21 |
| `memory_near.channels.ledge` | 4 096 | 4 096 | 38,72 | 30,82 |
| `memory_near.channels.drop` | 4 096 | 4 096 | 45,45 | 36,19 |
| `memory_near.channels.water` | 4 096 | 4 096 | 17,92 | 17,92 |
| `memory_near.channels.movable` | 4 096 | 4 096 | 47,51 | 38,87 |
| `memory_near.channels.familiar` | — | 4 096 | — | 17,92 |
| `memory_near.ground_height_cm` | 16 384 | 16 384 | 1742,49 | 1782,54 |
| `memory_near.height_valid` | 4 096 | 4 096 | 567,41 | 572,77 |
| `memory_far.channels.confidence` | 10 000 | 10 000 | 2607,63 | 2365,73 |
| `memory_far.channels.free` | 10 000 | 10 000 | 2606,96 | 2365,39 |
| `memory_far.channels.wall` | 10 000 | 10 000 | 440,70 | 887,05 |
| `memory_far.channels.ledge` | 10 000 | 10 000 | 84,81 | 331,49 |
| `memory_far.channels.drop` | 10 000 | 10 000 | 100,47 | 425,97 |
| `memory_far.channels.water` | 10 000 | 10 000 | 45,89 | 67,32 |
| `memory_far.channels.movable` | 10 000 | 10 000 | 79,33 | 69,60 |
| `memory_far.channels.familiar` | — | 10 000 | — | 791,53 |
| `memory_far.ground_height_cm` | 40 000 | 40 000 | 2067,74 | 3845,96 |
| `memory_far.height_valid` | 10 000 | 10 000 | 375,38 | 793,96 |
| `teacher_hint.next_corner_cm` | 12 | 12 | 9,05 | 8,64 |
| `teacher_hint.path_cm` | 4 | 4 | 3,35 | 3,43 |
| **The whole record, raw** | **173 838** | **187 934** | — | — |
| **Initial total gzip of the sample** | — | — | **17549,57** | **20082,35** |

## Where the time went prepare

NAS-reading measured by copying a compressed episode to a local disk. Then locally separately measured unpacking gzip and creation NumPy-view. Then the previous one was launched prepare. Therefore, NAS and inflate in the table are separate dimensions, they cannot be added to the total time prepare. NAS could have used a warm CIFS cache; cold reading was not measured here. Enclosed `concatenate` is included in encoder and does not refold with it.

All times below - seconds for an entire episode; number of solutions saved to account for different lengths.

| Corpus/episode | Decisions | NAS read | Local inflate | encode_features | _pack | NPZ write | Prepare everything |
|---|---:|---:|---:|---:|---:|---:|---:|
| v4 / `approach-04808ba0fc652709` | 178 | 0,0119 | 0,0365 | 0,2006 | 0,0208 | 0,2072 | 0,4875 |
| v4 / `follow-0bb03a021451e51e` | 2 400 | 0,1810 | 0,5495 | 2,6119 | 0,3656 | 3,3485 | 7,3423 |
| v4 / `jump-0000` | 21 | 0,0084 | 0,0026 | 0,0220 | 0,0023 | 0,0153 | 0,0548 |
| v4 / `object-0032751bfb828bdc` | 212 | 0,0173 | 0,0413 | 0,2199 | 0,0261 | 0,2991 | 0,6220 |
| v4 / `point-0001b89e9fe43a9b` | 449 | 0,0426 | 0,0916 | 0,4651 | 0,0552 | 0,6856 | 1,3597 |
| v5 / `approach-04808ba0fc652709` | 271 | 0,0260 | 0,0736 | 0,3193 | 0,0325 | 0,4851 | 0,9469 |
| v5 / `follow-03fa4eb117d3c004` | 2 400 | 0,1920 | 0,6033 | 2,8769 | 0,4203 | 4,4497 | 8,7546 |
| v5 / `jump-0000` | 17 | 0,0090 | 0,0023 | 0,0193 | 0,0019 | 0,0133 | 0,0486 |
| v5 / `object-0cafe3ae478c7a96` | 889 | 0,0741 | 0,2118 | 0,9997 | 0,1103 | 1,5375 | 3,0294 |
| v5 / `point-0001b89e9fe43a9b` | 304 | 0,0383 | 0,0770 | 0,3511 | 0,0378 | 0,6245 | 1,1396 |
| v5 / `water-0709851d1a1d436a` | 222 | 0,0309 | 0,0578 | 0,2483 | 0,0289 | 0,3427 | 0,7152 |

Total profile v4: prepare 9,866 s encoding + pack 3,989 s, writing NPZ 4,556 s  v5: 14,634 / 5,446 / 7,453 s It is the assembly of features and compression of NPZ that occupy the main part of the usual prepare. The creation of NumPy-view took only 0,000587 / 0,000770 s the.

## Why is the usual choice chosen XZ

Eight reversible recipes were tested on the same samples before implementation. Here the block is 128 solutions, the coefficients relative to the existing ones are indicated gzip;  payload trial sizes did not include future file binding. Each transform was reverse-recovered, each codec was unpacked and hashed by all the original bytes.

| Recipe | v4 | v5 |
|---|---:|---:|
| `raw_zstd9` | 1,626× | 2,561× |
| `raw_lzma6` | 2,288× | 3,545× |
| `field_byte_shuffle_zstd9` | 2,170× | 2,435× |
| `field_byte_shuffle_lzma6` | 2,865× | 3,478× |
| `residual_spatial_byte_shuffle_zstd9` | 1,945× | 2,145× |
| `residual_spatial_byte_shuffle_lzma6` | 2,388× | 2,893× |
| `residual_spatial_bit_shuffle_zstd9` | 1,596× | 1,743× |
| `residual_spatial_bit_shuffle_lzma6` | 1,985× | 2,249× |

Earlier tests with 32 and zlib6 blocks only yielded a number of 1,399× / 1,531×. For v5, the simplest past option is chosen: the original bytes + LZMA2, without permutations. Continuous standard XZ then gave everything v5 4,091×; this is the final number, not the trial number 3,545×.

## A broken parity and one era

Standard - `scripts/nav_bc_data.py` from the commit `0dd559f12`, SHA-256 `72649a7a224d839ecba3d941b5c6aab03fa5b514d9508ec8980be5515a05f2fa`. For 50 episodes, only the resolver list was replaced by families; encoder standard has not changed. The order remained the original.  dtype, shape and all bytes of packed arrays were compared, then deployed inputs and targets by segments were compared.  class_counts, action_change/weight, auxiliary, splits, eye_layout and QQ are also tested preprocessing.

| Body/entrance | Episodes | Decisions | Packed-array | Deployed arrays | Decisions with familiar ≠ 0 | Loss old and new |
|---|---:|---:|---:|---:|---:|---:|
| v4 / hd | 50 | 38 959 | 1 000 | 17 318 | 0 | 0.6802655669340054 |
| v5 / hd-familiar | 50 | 37 851 | 1 100 | 16 842 | 22 706 | 0.6926246889224723 |

For each case, one complete era of the old NPZ input and one direct XZ input is performed: seed 17, batch 4, segment 32, lr 0,0003, CPU, 1 stream without initial weights, deterministic algorithms Torch. All components of loss and all tensors of the model and optimizer matched.  checkpoint files are not completely compared: containers and times may differ.

### Test replacement of a separate prepare (rejected for the standard path)

| Corpus, 50 episodes | Old prepare, with | New index in memory, with | The relationship of time |
|---|---:|---:|---:|
| v4 | 113,878 | 1,378 | 82,65× |
| v5 | 120,885 | 1,223 | 98,86× |

It is **indexing** acceleration, not all learning. Direct input does not write NPZ: XZ decompression and previous card encoding are performed when the episode is loaded in each era.

### Time of one era: the limitation is greater 20%

Same 50 episodes and recipe in every line. "The NPZ era" already has a ready-made cache; prepare shown separately, without concealing its value. NPZ was on the local NVMe Ryzen in the check folder, XZ was read with NAS. The full load path for training was measured, including its carrier and the construction of features.

| Corps | Episodes/solutions | The NPZ era, with | The XZ era, with | Slowing down an era | Prepare + the first NPZ era, with | Index + First XZ Age, with |
|---|---:|---:|---:|---:|---:|---:|
| v4 | 50 / 38 959 | 109,683 | 153,403 | +39,86% | 223,561 | 154,781 |
| v5 | 50 / 37 851 | 94,612 | 145,348 | +53,62% | 215,498 | 146,571 |

**XZ slower than 20% in both controls.** It removes the separate prepare and reduces the case, but the current serial downloader re-builds the maps on the maps CPU. In the first run, prepare savings cover this difference; in many times, the loading price is repeated. GPU and the multiprocess loader was not measured by this run.

The first `BatchLoader` variant in `nav_bc_train.py` performed unpacking of XZ **and**  encoder in four spawn processes, holding the current and one next packed uint8/fp16 batch. Issues strictly follow `training_batches`, parent RNG is not used by the bootloader, CUDA only works in the parent. Pool reused between eras, no permanent caches of the case. Below are measured the expansion to 8 processes and subsequent preload across the boundary of the eras. NPZ-path remains consistent.

 `bash scripts/nav-lean-data-remote.sh loader` mode via `nav_job.py` prepares the same 50 episodes of v5 and v4 once and shares two checks.  CPU - beat parity packed / deployed arrays and one deterministic era NPZ/XZ, batch 4, segment 32, threads 1.  Ryzen GPU has two eras of each path in normal mode without deterministic, batch 8, segment 64, threads 6: time and RAM, the proximity of loss with rtol=0,001 / atol=0,000001. Seed 17, lr 0,0003 and the same initialization without checkpoint in both controls. NPZ — local NVMe, XZ — NAS. Peak RSS/PSS loaders and entire process tree is measured every 0,5 s; RSS summarizes the common pages, and PSS distributes them between the processes.

### First attempt: 4 process, one next batch

`4e32f5860957` the exit 0: 11 pytest passed over 6,93 c, command 1042,596 s;  gq: 1044 with and 9,8 GB. CPU-loss again **bitwise**: v5 `0.6926246889224723`, v4 `0.6802655669340054`; all components of loss, model and optimizer matched.  1100 / 1000 packed arrays and 8624 / 8890 deployed arrays (64 segment + next frame); familiar non-zero on 22706 solutions v5.

| Corps | GPU NPZ,  1 / 2 era, with | GPU XZ,  1 / 2 era, with |  NPZ → XZ, with | Slowdown | Prepare / index, with |  20 Era Projection NPZ → XZ |
|---|---:|---:|---:|---:|---:|---:|
| v5 | 27,530 / 27,222 | 41,468 / 37,191 | 27,376 → 39,330 | +43,664% | 120,042 / 1,165 | 667,564 → 787,759 |
| v4 | 25,574 / 25,278 | 36,989 / 34,640 | 25,426 → 35,814 | +40,857% | 113,094 / 1,396 | 621,613 → 717,680 |

**Both speed criteria are not met in both buildings.** The projection uses the measured average of two GPU-Age `prepare + 20 × mean_epoch` and `index + 20 × mean_epoch`.

| Body, XZ on GPU | Peak RSS / PSS 4 bootloaders, byte | Peak RSS / PSS of the whole tree, byte |
|---|---:|---:|
| v5 | 4779061248 / 3972914176 | 9334804480 / 8332214272 |
| v4 | 4415873024 / 3619891200 | 8896798720 / 7891325952 |

GPU-loss untested by bit. For v5, the absolute difference between 0,000086730 / 0,000114001 eras: both are in tolerance.  v4 — 0,000012711 / **0,002485512**: The Second Era **snuffed out rtol=0,001 / atol=0,000001**. This is recorded as a mismatch in `loss_comparison`, not as a successful intimacy test. CPU-parity. Sources: `/mnt/shared/gothic-ai/nav-lean-data/loader-results/loader-v5/summary.json` and `loader-v4/summary.json`, stories — `cpu-epoch-*` / `gpu-epoch-*`.

### Second and final attempt

`bash scripts/nav-lean-data-remote.sh loader-final` target **8 processes and the following two batch** (no more than three packed batch together), gq quiet **28  2800% CPU, 20 GiB RAM, 4 GiB VRAM**. This is the limit of RAM of your current profile gq; queue. Continued implementation CPU- parity and two GPU-Epochs of every path along the same 50+50 episode. Exit separate: `/mnt/shared/gothic-ai/nav-lean-data/loader-final-results/`; first attempt is maintained.

`38b02e45eadb` the exit 0: 11 pytest passed over 6,87 c, command 1001,459 s;  gq: 1003 with and 13,4 GB. CPU-parity again exact on 50+50: loss v5 `0.6926246889224723`, v4 `0.6802655669340054`, all components of loss and the model/optimizer states are the same. Packed/the deployed arrays and familiar are covered in the same volume as in the first attempt.

| Corps | GPU NPZ,  1 / 2 era, with | GPU XZ,  1 / 2 era, with |  NPZ → XZ, with | Slowdown | Prepare / index, with |  20 Era Projection NPZ → XZ |
|---|---:|---:|---:|---:|---:|---:|
| v5 | 27,192 / 27,034 | 37,311 / 37,164 | 27,113 → 37,238 | +37,345% | 120,294 / 1,182 | 662,548 → 745,938 |
| v4 | 25,767 / 25,484 | 36,162 / 31,309 | 25,625 → 33,736 | +31,649% | 113,552 / 1,411 | 626,061 → 676,126 |

| Body, XZ on GPU | Peak RSS / PSS 8 bootloaders, byte | Peak RSS / PSS of the whole tree, byte |
|---|---:|---:|
| v5 | 9497260032 / 7708873728 | 14938910720 / 12917954560 |
| v4 | 8638799872 / 6858113024 | 13081911296 / 11069443072 |

Both thresholds on 50 episodes are again not crossed. GPU-loss v5 attestation; v4 — the difference between the second **0,001944772**, more rtol=0,001 / atol=0,000001. CPU-loss it's the same thing. Sources: `loader-final-results/loader-v5/summary.json`, `loader-v4/summary.json` and `gpu-epoch-*/history.json`  NAS. After analyzing the waiting batch, the 200 v5 was measured with preloading through the eras; the result below also retains prepare and NPZ.

###  batch Expectation and Bottleneck

For XZ, the timer measures the lock-in of the master process in orderly `Future.result()` collection, excluding model operation, unpacking packed inputs in the parent, and CPU pool/task creation costs. For NPZ – synchronous reading/decode batch. `load_wait_per_batch_seconds` it stores all 7 batch in every GPU era. GPU-utilization not separately measured.

| Corps/Way/Era | The whole era, with | Loading/waiting, with | First batch, with | The rest of batch together, with | Load/expectation ratio |
|---|---:|---:|---:|---:|---:|
| v5 NPZ 1 | 27,192 | 8,496 | 2,079 | 6,416 | 31,24% |
| v5 NPZ 2 | 27,034 | 8,516 | 2,132 | 6,384 | 31,50% |
| v5 XZ 1 | 37,311 | 13,439 | 12,277 | 1,162 | 36,02% |
| v5 XZ 2 | 37,164 | 12,575 | 11,045 | 1,530 | 33,84% |
| v4 NPZ 1 | 25,767 | 8,720 | 2,060 | 6,660 | 33,84% |
| v4 NPZ 2 | 25,484 | 8,710 | 0,791 | 7,919 | 34,18% |
| v4 XZ 1 | 36,162 | 11,363 | 11,363 | 0,000071 | 31,42% |
| v4 XZ 2 | 31,309 | 5,328 | 5,328 | 0,000075 | 17,02% |

**Preparation and transmission of the first batch remains on the critical path of every era**,  v5 expects 11–12 in both eras, and v4 — 11,36 / 5,33 with both eras. After the first batch, the queue is mostly in time: the expectation of v4 is almost zero, v5 — 1,16–1,53 with the remaining six batch. Poole already lived all the learning, but the line to correction was emptied between eras. These numbers are related to 50 episodes; they don't prove the same rate of deceleration on the full body.

All the slowdown in waiting is not explained. Average Epoch Time Less Measured Load/Expectation: v5 NPZ/XZ **18,607 / 24,231 with**, v4 **16,911 / 25,391 with**. Here remain the work of the parent (unpack, assembly and transfer of tensors), service transmission of results, task delivery and competition for CPU / memory; their individual shares, including fixed start costs, are not divided by this measurement. Data does not indicate the remainder NASspecific codec or GPU-core and cannot be linearly transferred the percentage of 50 episode 700. To select the path, the 200 episode measurement is performed below.

### The Last Circle: 200 Episodes and Preloading the Next Era

`BatchLoader` the same executor is used for all learning. Now a limited queue also crosses the boundary of eras: the latest batch the current era is starting to decode the first batch next **up to** transmission batch learning cycle. The queue contains only the current and up to three following packed batch; this is the general limit on the boundary of the epochs. The saved prefix is checked for matching with the next `training_batches(seed + epoch)`. Global RNG is not used. There is no disk cache of records, old episodes are released as consumption.

`bash scripts/nav-lean-data-remote.sh loader-200` submitted one quiet application: **200  v5 / 140502 solutions**, 8 processes, 3 following batch, GPU batch 8 / segment 64 / threads 6 / seed 17 / lr 0,0003, two NPZ eras and XZ. Old prepare from gzip measured separately; NPZ — local NVMe, XZ — NAS.  **4400 packed-arrays and 32186 deployed**, familiar non-zero on **73073** solutions tested. On the nested initial sample, 50 / 37851 CPU-loss of both eras coincided beatically: **0.6926246889224723 / 0.6693076698041549**; all components of loss and the final states of the model/optimizer. The tag statistics of this sample are checked with NPZ, the second cache was not created.

Resources: **28 streams / 2800%, RAM 20 GiB, VRAM 4 GiB**. gq max — **1 h**, free-standing nav_job — **59 min**, Python faulthandler — **50 min**. To avoid affecting the `36832704219c` check, the launch is isolated in `~/gothic-ai/nav-lean-data/scale200/`:  source, input, .venv, uv-cache, and scratch. `e2831dad4c42`  exit 0: **11 pytest passed  6,97 with**, the team **1698,461 with**; journal gq: **1700 c and peak 14,5 GB**. Results — `/mnt/shared/gothic-ai/nav-lean-data/scale200/loader-200-results/`; read together with prepare results, queue not surveyed.

| Path | GPU  1 era, with | GPU  2 era, with | Medium, with | Prepare / index, with | Projection of 20 epochs, with |
|---|---:|---:|---:|---:|---:|
| NPZ, local NVMe | 103,081 | 103,402 | 103,242 | 447,624 | 2512,458 |
| XZ, NAS | 134,597 | 120,803 | 127,700 | 4,411 | 2558,409 |

 XZ **+23,690%** Middle Era, Warm Second — **+16,828%**. The average +20% threshold is not met, so the standard path remains prepare → NPZ. **In 20 eras, the paths are almost equal**: the average projection is different from the measured average **45,951 s (+1,829%)**. This is a projection, not an actual launch of 20 eras; the middle of the two eras includes the initial start. On the full 700 train episodes, these times are not extrapolated.

| Path/Epoch | Loading/waiting, with | First batch, with | The rest of 24 batch, with | Share of time of an era |
|---|---:|---:|---:|---:|
| NPZ 1 | 32,107336 | 2,302919 | 29,804417 | 31,148% |
| NPZ 2 | 31,867464 | 0,713519 | 31,153945 | 30,819% |
| XZ 1 | 13,856671 | 13,856164 | 0,000507 | 10,295% |
| XZ 2 | 0,000971 | 0,000010 | 0,000961 | 0,000804% |

**Preloading across the boundary of epochs eliminated the re-waiting for the first batch**: in the second XZ era, the first batch took about 10 μs all 25 batch is less than 1 ms.  NAS pipeline → unpacking → encoder manages to supply the main process; in the warm era of starvation, the queue is not visible. Therefore, there is no reason to call NAS reading or waiting for unpacking the reason for the remaining +16,8%. After deducting the loading timer/queue of the NPZ era, **70,974 / 71,535 with**, XZ — **120,741 / 120,802 with** are occupied: the remainder is localized outside `Future.result()`, in the active learning path and its interaction with background processes. Receiving/copying packed data, unpack, assembling/transferring tensors, the GPU step itself and competition for CPU/memory were not separately profiled; it is impossible to choose one proven cause from them. Cold 13,856 first batch also not divided into NAS, codec and encoder. The prepare check below does not show read/prep regression from XZ, but allows for warm CIFS cache. The historical hanging of NAS is not explained by this.

| Path | Peak RSS / PSS bootloaders, byte | Peak RSS / PSS of the whole tree, byte |
|---|---:|---:|
| NPZ | 0 / 0 | 4176560128 / 4163302400 |
| XZ, 8 processes | 9214046208 / 7399573504 | 14741274624 / 12780822528 |

GPU-loss the difference is approximately: the absolute difference **0,001769438 / 0,000433412**. The first era has passed rtol=0,001 / atol=0,000001, second-in-admission; GPU-parity-beat. The exact CPU parity of the two eras was confirmed separately.

### Checking the return prepare

`36832704219c` (`bash scripts/nav-lean-data-remote.sh prepare`)  **exit 0**, **552,794 with** team, gq: 553 s journal. **42 pytest passed  6,67 with**. On the same 50 episodes of each case, the frozen prepare from gzip and the current prepare from XZ: all `index.json`, SHA-256 bytes of each NPZ and dtype/shape/bytes of all packed arrays, including familiar, **match**. Caches fresh on local NVMe, sources — NAS; reading could use a warm CIFS cache.

| Body/entrance | Episodes/solutions | Gzip prepare, with | XZ prepare, with | Change of change | NPZ bitwise | Packed-bitwise |
|---|---:|---:|---:|---:|---:|---:|
| v5 / hd-familiar | 50 / 37851 | 120,529 | 117,383 | −2,610% | 50 / 50 | 1100 |
| v4 / hd | 50 / 38959 | 112,792 | 114,506 | +1,520% | 50 / 50 | 1000 |

Both indexes matched as structures and as complete files; cache-out — **bitwise**.  v5 is covered with 22706 solutions with non-zero familiar.  `XZ ≤ 1,2 × gzip` restriction is implemented in both enclosures. Sources: `prepare-results/prepare-v5/summary.json`, `prepare-v4/summary.json`; there are preserved hashes and sizes of each NPZ. It's a confirmed state path after the rollback.

 `1246accf6e03` application halted via 198 from before completion of first GPU era: `adaptive_avg_pool2d_backward_cuda` does not support deterministic backward. Therefore, the exact check is transferred to CPU, GPU measurement is performed without deterministic. This is a failure of the test bench preparation, measured by GPU-eras in it is not.

## Hanging up d6b89556f694

Original log found in `/mnt/shared/gothic-ai/nav-dagger4/logs/round1-02-prepare.log`. Last line completed: `cache 59/100 object-12cf85eace0e199a: 354 steps`. The next in the frozen order should be `object-1369a034b01b7a62`: index 259, part 60 number 1272 solution, 25 471 931 byte gzip. The absence of the beginning line of the episode in the old log does not allow you to prove that he was hanging.

The entire `[200:300]` replay was completed **100/100  179,632 with**. Candidate No60 passed **4,089 with**: header 0,022; SHA-256 0,089; read/inflate 0,303; encoder 1,317; pack 0,160; NPZ 2,151 s Hanging up never happened again.

**Historical cause and exact hanging episode not established.** The old process stack is missing. There is no reason to call NAS the reason: the re-reading ended quickly; this does not preclude the temporary shutdown of NAS in the initial launch.

For the `scripts/gq.py` code, systemd receives `RuntimeMaxSec = max × 1,25`:  `--max 2h` is 9000 s (2,5 h), then `TimeoutStopSec=60` and `KillMode=control-group`. Independent deadline in `execute()` is only enabled for this version `interactive`. This is an observation from the source, not a proof of the parameters of the historical unit, nor an explanation of the 22 clock. The queue and its installed code did not change in this task.

## Protection of navigation applications

[`nav_job.py`](../../../scripts/nav_job.py) wraps the entire team: assembly, setting up environment, reading, learning, archiving within the phase.  deadline — `max - min(60, max × 0,1)`: 119 minutes at gq 120. Pulse - every 30 s  timeout logs its own PID, commands and kernel wait-channel, Python gets SIGABRT with `-X faulthandler`,  TERM, via 5 s, is the KILL of its group; final — exit 124.  uninterruptible I/O status is reflected by diagnosis, expectation of completion after KILL is limited.

 26 covered by previous shell feed points, launcher lean-data and sequels v4/v5/PPO. Direct Python, Python-descendant shell, non-zero exit preservation and continuation command formation tested. In real probe — 25 pulses, maximum interval of 30,007 s; in conversion/parity – 165, 30,009 s In the final prepare — **18 pulses / maximum 30,005 with**, in loader-200 — **56 / 30,026 with**. Pulse refers to an executable application, not waiting for admission.

## Startups, initial results and cleaning

| Application | Work | Result |
|---|---|---|
| `d13186049d3c` | field profile /prepare, repeat v4 [200:300] | exit 0; 272 journal gq; replay 100/100 |
| `e710637adc82` | 4  pytest target files, 8 lossless recipes | 84 passed / 4,48 s; exit 0; team 757,627 s |
| `e7f63331118e` | 3 target pytest file, the entire v5, 2 × 50 episodes and 4 BC era | 75 passed / 2,71 s; exit 0; team 4968,311 s |
| `dffdc1929df4` | first-run loader tests | 2 failed / 9 passed, 2,36 s; exit 1 before measurement: zero time_ms fixture; corrected |
| `1246accf6e03` | check-up GPU with deterministic | exit 1,  197,163 command with: Unsupported adaptive_avg_pool2d backward; CPU/GPU-checks are divided |
| `4e32f5860957` | 4 loader 50+50, CPU-parity/ GPU-time | 11 passed / 6,93 s; exit 0; team 1042,596 s; speed |
| `38b02e45eadb` | 8 loaders 50+50 wait batch | 11 passed / 6,87 s; exit 0; team 1001,459 s; speed |
| `36832704219c` | XZ prepare vs. gzip, bytes of cache 50+50 | 42 passed / 6,67 s; exit 0; team 552,794 s; both caches are bitwise equal, time is within +20% |
| `e2831dad4c42` | 200 v5, preload through the eras, CPU parity of 2 eras on 50 | 11 passed / 6,97 s; exit 0; team 1698,461 s;  GPU-age +23,690%, saved rollback |

For `e7f63331118e` journal gq: duration 4970 c. waiting 564 c and peak 4,66 GB;  `e2831dad4c42` — 1700 with and 14,5 GB. The queue was not polled: the results and logs of completed applications were read after their completion. The hard tests were carried out through gq  Ryzen. Full regression and e2e gameplay did not start: the engine and the behavior of the game did not change.

The numerical results are maintained under `/mnt/shared/gothic-ai/nav-lean-data/`:

- `results/profile-v4/summary.json`, `results/profile-v5/summary.json`: field and phase.
- `results/replay-v4-200-300/summary.json`: repeat 100 episode.
- `probe-results/probe-v4/summary.json`, `probe-results/probe-v5/summary.json`: eight recipes.
- `convert-results/conversion-v5.json`: the entire body, hashes and sizes of each episode.
- `convert-results/parity-v4/summary.json`, `convert-results/parity-v5/summary.json`: parity;  `epoch-old/history.json` and `epoch-direct/history.json` are the eras of the eras.
- `convert-results/job.log`: tests, pulse and completion. The results were transferred and checked by the archiver gq.
- `loader-results/loader-v4/summary.json`, `loader-v5/summary.json`: first GPU attempt.
- `loader-final-results/loader-v4/summary.json`, `loader-v5/summary.json`: second GPU Trial and Epochic Waiting batch.
- `prepare-results/prepare-v4/summary.json`, `prepare-v5/summary.json`: a broken cache comparison and prepare time from gzip/XZ.
- `scale200/loader-200-results/loader-v5/summary.json`: 200 v5; `gpu-epoch-*/history.json` —  GPU eras, `cpu-epoch-*/history.json` is the exact CPU parity of two eras.
- `prepare-results/cleanup.json`, `scale200/loader-200-results/cleanup.json`: clean-up.

Cleanup confirmed by `cleanup.json` and separate file system check: **all 6 directories are missing**. In the main task, `scratch`, `uv-cache`, `.venv`: **145 / 28577 / 16933** file records are deleted (45655 total); in `scale200` — **10 / 16848 / 16828** (33686). These are logical file records, not estimating the physical space released: possible hardlink. Previously, after the initial conversion, 31173 records of recreated files were also deleted. Local temporal environments and short data pytest-check on Mac removed. The engine’s own assembly was not created. New case, NAS results and all original data saved; other people’s files and processes are not affected.
