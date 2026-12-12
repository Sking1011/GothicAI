#  3D generation: package pilot and barrel sample

## Package pilot 10 × 2 × 2: result

2026-10-20, one window on dev-ubuntu (RTX 3090 24 GB) ** 21 variant from 40 saved - all 20 TRELLIS v1 and first TRELLIS.2 512.** Second TRELLIS.2 Challenge Ends cgroup OOM (SIGKILL, exit 137); the remaining 18 combinations of this model did not start after the death of the process. Below are all 40 combinations, including every setback and skip. There were no recurrent inferencings after OOM.

**Gemma  Decider is restored and re-responsible. Simple - 424/469 s, total interval 469 s (7 min 49 s), less than allowed 3600 s.** Voxtral/VoxCPM  PID 556920/3359086 is still the same. Final replies Gemma `/v1/models`, Decider, Voxtral `/health`, VoxCPM — HTTP 200/426/200/426; four-unit active.  GPU before and after window – 18 981 MiB, with stopped Gemma/Decider — 6944 MiB. Other processes, containers and machine settings have not changed.

All right **21/21 `raw.npz`** copied Mac in `~/.local/share/gothic-ai/content-staging/mesh3d-pilot/batch/<concept-stem>/<model>-s<seed>/` together `meta.json`, `memory.jsonl` and `batch.jsonl`; SHA-256 matched with dev-ubuntu for each file. Models in tracks - `trellis` and `trellis2` (always 512). The total NPZ — **310 713 155 byte**, 10 652 209 vertices and 21 644 200 triangles. CPU- 21/21 verification: types and fields correspond to the contract, all finite numbers, indexes are permissible, attributes 0…1, counters coincide with metadata.

### Window conditions and restoration

```sh
pgrep -lx Gothic2Notr || echo no game
bash scripts/content/mesh3d/run-mesh3d.sh \
  --batch --max-downtime 3600 --authorization pilot-20261020-batch-60m
```

Both Mac tests gave `no game`. Before the service stops, the total `~/gothic-ai/materials/gpu.lock`, actual cgroup scope `MemoryMax=20G`, `MemorySwapMax=0`, `memory.oom.group=1` and **MemAvailable 26 822 348 KiB = 25,580 GiB ≥ 24 GiB**.  24 GB threshold specified by the user for the unchanged limit 20 GiB; freeing someone else's memory was not required. All 10 PNG from `content-sources/mesh3d-pilot/` transferred unchanged, SHA-256 inputs matched with 10/10 inputs Mac.

Run ID: `20261020T131753Z-pilot-20261020-batch-60m-32728`. Server files — `~/gothic-ai/mesh3d/runs/<run-id>/batch/`. Each model is loaded once in a separate process, order v1 → TRELLIS.2 512.  1024 Cascade Has Not Been Launched.  `pilot-20261020-batch-60m` tag used by one window; `authorizations/<метка>.tsv` this is a simple one that is separate from the former 592 s `downtime.tsv`.

| Event | UTC |
|---|---|
| Preflight; scope 20 GIB/ swap 0, MemAvailable ≥24 GiB | 13:17:54 |
| Gemma and Decider stop-request | 13:17:55 |
| v1 start | 13:17:56 |
| v1 finished, exit 0; TRELLIS.2 512 start | 13:22:48 |
| TRELLIS.2 cgroup OOM, exit 137 | 13:24:52 |
| Both services received start from the trap | 13:24:53 |
| Gemma respondent; simple 424  | 13:24:59 |
| Decider he says, window's closed; simple 469  | 13:25:44 |

In this run, the readiness of services was checked consistently.  F1 launcher records first successful response of each service by independent review; historical values of 424/469 with retained without recalculation.

The maximum 2970 is allocated to the generation from the first stop-request, then to 10 with for forced termination and to 15 with for scope stop – to 3000 second. The latest 600 with permission reserved for restoration. The process of generation was completed through 417 from the first stop-request; both services were restored via 469.

### Seconds, memory and triangles in all variants

`Всего` — `meta.seconds`; `Инференс+raw` — `inference_seconds`, including attribute conversion, save and CUDA sync, without downloading the common model. The first download of v1 took **15,302 with**, TRELLIS.2 — **38,344 with**; the first inferens also includes warming up. The loading didn't repeat. RSS* — high-water mark the life of the process, so subsequent options inherit the maximum achieved.  torch allocated/reserved peaks reset before each variant. Memory in MiB.

For the killed variant, `≥` means the last value saved, not the guaranteed final peak/full duration. `—` measurement means no measurement: the option has not started or has not completed.

#### TRELLIS v1

| Concept | Sid | Outcome | All of it | Inference+raw, with | RSS*, MiB | torch allocated, MiB | torch reserved, MiB | Triangles |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| barrel-v1 | 1 | ok | 50.818 | 35.452 | 5775.336 | 10776.698 | 15422.000 | 1016258 |
| barrel-v1 | 2 | ok | 13.883 | 13.812 | 5775.336 | 10888.696 | 15874.000 | 1065350 |
| barrel-v2 | 1 | ok | 12.166 | 12.085 | 5775.336 | 10317.516 | 13896.000 | 1019184 |
| barrel-v2 | 2 | ok | 14.134 | 14.062 | 5775.336 | 10907.360 | 15938.000 | 1083776 |
| bench-v1 | 1 | ok | 7.523 | 7.457 | 5775.336 | 9588.140 | 11474.000 | 224176 |
| bench-v1 | 2 | ok | 7.527 | 7.463 | 5775.336 | 9570.375 | 11414.000 | 241092 |
| bench-v2 | 1 | ok | 7.555 | 7.490 | 5775.336 | 9576.445 | 11434.000 | 298540 |
| bench-v2 | 2 | ok | 7.511 | 7.444 | 5775.336 | 9575.091 | 11414.000 | 294432 |
| chest-v1 | 1 | ok | 17.865 | 17.782 | 5775.336 | 11263.591 | 16630.000 | 1111548 |
| chest-v1 | 2 | ok | 16.239 | 16.173 | 5775.336 | 11347.459 | 16058.000 | 1170942 |
| chest-v2 | 1 | ok | 14.210 | 14.125 | 5775.336 | 11300.283 | 16098.000 | 928602 |
| chest-v2 | 2 | ok | 14.043 | 13.961 | 5775.336 | 10982.877 | 15406.000 | 945378 |
| crate-v1 | 1 | ok | 19.359 | 19.281 | 5775.336 | 12286.673 | 16372.000 | 1510538 |
| crate-v1 | 2 | ok | 20.572 | 20.502 | 5775.336 | 12425.730 | 16454.000 | 1509388 |
| crate-v2 | 1 | ok | 13.756 | 13.683 | 5775.336 | 10537.375 | 14806.000 | 1026392 |
| crate-v2 | 2 | ok | 15.818 | 15.747 | 5775.336 | 11098.547 | 15894.000 | 1040360 |
| table-v1 | 1 | ok | 8.391 | 8.322 | 5775.336 | 9744.201 | 12154.000 | 340848 |
| table-v1 | 2 | ok | 8.622 | 8.557 | 5775.336 | 9806.098 | 11782.000 | 481516 |
| table-v2 | 1 | ok | 7.994 | 7.920 | 5775.336 | 9645.233 | 11718.000 | 332212 |
| table-v2 | 2 | ok | 7.676 | 7.606 | 5775.336 | 9639.208 | 11698.000 | 302692 |

#### TRELLIS.2 512

| Concept | Sid | Outcome | All of it | Inference+raw, with | RSS*, MiB | torch allocated, MiB | torch reserved, MiB | Triangles |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| barrel-v1 | 1 | ok | 94.217 | 55.792 | 16662.570 | 3681.776 | 5322.000 | 5700976 |
| barrel-v1 | 2 | oom_kill | ≥27.369 | — | ≥20559.344 | ≥3592.374 | ≥5796.000 | — |
| barrel-v2 | 1 | not_run | — | — | — | — | — | — |
| barrel-v2 | 2 | not_run | — | — | — | — | — | — |
| bench-v1 | 1 | not_run | — | — | — | — | — | — |
| bench-v1 | 2 | not_run | — | — | — | — | — | — |
| bench-v2 | 1 | not_run | — | — | — | — | — | — |
| bench-v2 | 2 | not_run | — | — | — | — | — | — |
| chest-v1 | 1 | not_run | — | — | — | — | — | — |
| chest-v1 | 2 | not_run | — | — | — | — | — | — |
| chest-v2 | 1 | not_run | — | — | — | — | — | — |
| chest-v2 | 2 | not_run | — | — | — | — | — | — |
| crate-v1 | 1 | not_run | — | — | — | — | — | — |
| crate-v1 | 2 | not_run | — | — | — | — | — | — |
| crate-v2 | 1 | not_run | — | — | — | — | — | — |
| crate-v2 | 2 | not_run | — | — | — | — | — | — |
| table-v1 | 1 | not_run | — | — | — | — | — | — |
| table-v1 | 2 | not_run | — | — | — | — | — | — |
| table-v2 | 1 | not_run | — | — | — | — | — | — |
| table-v2 | 2 | not_run | — | — | — | — | — | — |

###  TRELLIS.2 Failure and Missing

`barrel-v1 / trellis2 / s2` — single-problem inference. After a successful s1, the same downloaded pipeline on the second call exceeded the available memory of its own scope.  13:24:52 systemd recorded `Result=oom-kill`, the core — `constraint=CONSTRAINT_MEMCG`, `memory.oom.group=1`; one generator killed PID 261177.  cgroup peak — **20 480 MiB**, as well as the set limit. Global host OOM Outside the Window **0**. Memory accumulation between calls in this pilot is not localized; there was no increase in the limit, a new window and a re-inferencing.

Last entry before kill: RSS **20 559,344 MiB**, torch allocated/reserved **3592,374/5796 MiB**, ≥27,369 s The last sample still contains `oom=0`: it was recorded a fraction of a second before the event, while OOM was confirmed by systemd/kernel logs. Original `meta.json` left with `outcome=running` as evidence of interruption; explicit entry added after window in `batch.jsonl`  `variant_interrupted / oom_kill`.

The remaining 18 combinations of TRELLIS.2 (both `barrel-v2`, `bench-v1/v2`, `chest-v1/v2`, `crate-v1/v2`, `table-v1/v2`) received `variant_skipped / not_run` with the cause model process killed by cgroup, trap restored services, single window allowed closed. Missing seconds, peaks and triangles marked `—`. It is one OOM failure, not two attempts at one mistake; replay.

Caught Python/CUDA exceptions packet records and continues; repeating the same mistake stops the process. **SIGKILL  cgroup is unintercepted and completes the entire model process**, therefore, the remaining options in this case require a separate decision on the window / memory. Tested pilot result: v1 passed all 20 variants; multiple TRELLIS.2 512 in a single process **did not pass the 20 GB limit on the second option**.

### The known limitation of TRELLIS.2: RAM between variants

In `low_vram=True` RAM accumulates between inferens in one process the first version ended at the peak RSS 16 662,570 MiB, the second reached ≥20 559,344 MiB and was killed by cgroup with a `MemoryMax=20G`.  RAM leakage when pipeline is reused remains a known limitation; the source inside the model is not localized.

Two correction options for a separate task:

- `low_vram=False` — refuse to move the weights between CPU and GPU; you will need to check that the model is available VRAM.
- A separate process for each option is to release all memory after it is completed; this will require the model to be reloaded and will change the current one-load per package condition.

Both options have not yet been implemented and tested.  merge maintains the existing mode; no new GPU windows and inferences.

### Five Comparative Sheets and CPU Previews

For each stored mesh, a `preview.png` 1120×1120 is created with the color of the vertices, without light and simplification, with the same orthographic camera (+Z up). All triangles are drawn with a CPU tool `preview_raw.py`. Heavy rendering done on Ryzen via `gq batch` (2 stream 12G, without GPU), then the sheets are reassembled by the original script through `gq quick`; launches exit 0. Preview delivered near NPZ to Mac.

Each JPG 2400×1184: lines - v1/v2 concepts, speakers - concept, v1 s1/s2, TRELLIS.2 512 s1/s2. Signatures show model, seat, inferencing +raw seconds and triangles; for interrupted second, the last entry, for omissions, the reason instead of the image.  21/21 PNG and 5/5 JPG tested, all five sheets examined.

- [Barrel](barrel-batch.jpg)
- [Shop](bench-batch.jpg)
- [Chest](chest-batch.jpg)
- [Box](crate-batch.jpg)
- [Tablet](table-batch.jpg)

Checks: `sh scripts/content/mesh3d/check-generate.sh` — **26 passed  19,21 with** without GPU/network, including 24 GB border, 23 GB failure, packet, deadline, resolution accounting and recovery. The GPU run itself: v1 exit 0 (20/20), TRELLIS.2 exit 137 (1 ok, 1 OOM, 18 not_run). SHA-256 NPZ 21/21 matched, numerical contract 21/21 passed CPU- preview 21/21 leaflet 5/5 ready. Blender, concepts, engine and `materials.json` have not changed.

## Barrel sample, 1 sid: result

2026-10-20, dev-ubuntu, RTX 3090 24 GB, 46 GiB RAM without swap. **TRELLIS image-large  TRELLIS.2-4B 512 created `raw.npz` and `meta.json`.** Both results are copied to Mac in `~/.local/share/gothic-ai/content-staging/mesh3d-pilot/smoke/`subdirectory `trellis/` and `trellis2-512/`; SHA-256 local NPZ matched with server. Gemma/Decider recovered and responded, Voxtral/VoxCPM did not stop. Total simple two windows — **592 s (9 min 52 s)**.

The input is a real `~/.local/share/gothic-ai/content-sources/mesh3d-pilot/barrel-v1.png` concept from [PR #312](https://github.com/kaifaty/GothicAI/pull/312), RGBA 1297×1212, alpha 0…255. SHA-256: `fd2e697f9c5627fdcdb5e9c828812e5708c2a3cb1761f1ea616b69fe7d4ee84f`. Sid **1**, CLI — `both`. GLB and no baking; prohibited rasterizers and background removal are not installed or imported.

```sh
pgrep -lx Gothic2Notr || echo no game
scripts/content/mesh3d/run-mesh3d.sh \
  --image ~/.local/share/gothic-ai/content-sources/mesh3d-pilot/barrel-v1.png \
  --seed 1 --model both
```

In front of both windows: `no game`. The successful second window was executed in **v1 → TRELLIS.2 512** order, one variant of each generator. The 1024 Cascade was not re-started: the first run showed the need for RAM above the new hard limit even minus the excluded weights.

| Indicator | TRELLIS v1 | TRELLIS.2 512, low_vram | TRELLIS.2 1024_cascade, window |
|---|---:|---:|---:|
| Attempts | 1 | 1 | 1 |
| Result | ok | ok | SIGKILL 137, global host OOM |
| Seconds by second `meta.json` | 52,999 | 95,233 | leftover; process 349 s |
| Peak torch allocated, MiB | 10 776,698 | 3 681,035 | written |
| Peak torch reserved, MiB | 15 422 | 5 322 | written |
| Peak RSS process, MiB | 5 775,484 | 16 642,469 | 29 103,18  RSS Anonymous at kill, Not Peak |
| Peak cgroup, MiB, including file cache | 9 625,117 | 20 480 | there was no limit |
| Tops | 508 102 | 2 681 081 | — |
| Triangles | 1 016 242 | 5 701 048 | — |
| `raw.npz`, byte | 14 607 063 | 84 924 332 | — |

Seconds of successful options include model loading, inference, attribute extraction/sampling, preservation, cleaning and final `nvidia-smi`;  launcher events have been followed by 56/98 s  `meta.json` contains revisions of sources and weights, licenses, sedes, sampler, axis (+Z up), nominal scale −0,5…0,5 without physical calibration and `nvidia-smi` before/after. CPU-check-in NPZ: indices are acceptable, all numbers are finitetypes `vertices/color` f32 and `faces` i32; linear 0…1.  TRELLIS.2 `metallic`/`roughness` — f32 at the top, ranges 0…0,835145 / 0,765128…0,826158; attributes are taken from the nearest centers of rarefied voxels without a rasterizer.

SHA-256 `raw.npz`:

- v1: `e5a64e5817d2734eb398cffdf03ff4fda1844c25bca1196366cfc1f029ecbcda`.
- TRELLIS.2 512: `5943a5b309cba2959bdd541aacfdfde0525dbe22ee217b9327fef540072a5ced`.

## Memory isolation in the second window

Prior to the service stop, `memory` delegation in cgroup-v2 manager user and actual limitations of individual test data were checked scope. `MemAvailable` — **27 696 108 KiB = 26,413 GiB**, above the required 26 GiB. Every worker Python check out your own scope beforehand `exec`:

```text
systemd-run --user --scope -p MemoryMax=20G -p MemorySwapMax=0
memory.max       = 21474836480
memory.swap.max  = 0
memory.oom.group = 1
```

`memory.oom.group` exhibited in a file of its own delegated cgroup: the installed version of systemd does not support the property `MemoryOOMGroup`. The limits of manager user and other processes do not change. The generator and its descendants are limited by their scope; launcher and the observer is outside. `meta.json` preloaded model; RSS  torch current/peak allocated/reserved is stored every second in atomic JSON and `memory.jsonl` with `fsync`. An outside observer writes cgroup current/peak/eventsincluding when the native code is GIL.  SIGKILL has the last stored values; it does not guarantee the capture of the last fraction of a second.

 TRELLIS.2 cgroup has reached the limit of `memory.events max=3753`, but **oom=0, oom_kill=0, oom_group_kill=0**.  v1 has all these meters 0. Cgroup peak this includes the file cache, so it exceeds the RSS. In the journal cores for the second window of new OOM-kill/global OOM **0**.

The bootloader used only the necessary flow weights: 512 excluded both flow 1024 (2,58 GB). For the cascade, only texture flow 512, 2 584 672 728 byte (2464,94 MiB). The previous 29 103 MiB of the anonymous RSS minus these weights give an estimate of around **26 638 MiB**, still above the limit **20 480 MiB**. Therefore, the 1024 replay was not allowed from memory; this is the first run score, not the new measurement.

## Windows and restoration

Successful run ID: `20261020T123646Z-seed1-59108`; server versions of `~/gothic-ai/mesh3d/runs/<run-id>/trellis/` and `trellis2-512/`. Events – `events.tsv`, simple – `downtime.tsv` in folder mesh3d. Common lock is the old one `~/gothic-ai/materials/gpu.lock`.

| Second window event | UTC |
|---|---|
| Preflight memory / window is open | 12:36:47 |
| Gemma stop-request / stop | 12:36:48 |
| Decider stop-request / stop; v1 start | 12:36:49 |
| v1 exit 0; TRELLIS.2 512 start | 12:37:45 |
| TRELLIS.2 exit 0; both services sent start | 12:39:23 |
| Gemma respondent | 12:39:29 |
| Decider respondent; window closed, exit 0 | 12:40:05 |

Simple count from `stop-request` to successful answer:

| Window | Gemma, with | Decider, with | General interval, with |
|---|---:|---:|---:|
| One, unsuccessful 1024 | 357 | 394 | 395 |
| Second, v1 + 512 | 161 | 196 | 197 |
| Summarized | **518** | **590** | **592** |

The full duration of the second window is 198 s, the limit of the additional window is 1380 s (23 min), the total downtime limit is 1800 s. Launcher reduces to 780 from generation and reserves 600 for recovery taking into account the previous downtime. After the window, all four active: Gemma `/health` HTTP 200, Voxtral `/health` HTTP 200, Decider and VoxCPM HTTP 426 (alive WebSocketThe server refuses without a Upgrade), backend VoxCPM `/health` HTTP 200. GPU before and after the second window — **18 981 MiB**.

First run ID — `20261020T121151Z-seed1-11485` window 12:11:52–12:18:28 UTC. `1024_cascade` finished sampling of the shape and material, but the kernel killed Python when decoding `constraint=CONSTRAINT_NONE`, `global_oom`, anonymous RSS 29 801 656 KiB (28,42 GiB). The sample maximum of all GPU was ≥19 373 MiB, including ASR/TTS; it's a lower bound, not a peak torch. `raw.npz`/`meta.json` if not created, lost torch peaks cannot be restored. In the second window, this unlimited scheme was not used; repeat-error 0.

## CPU-preview

`preview_raw.py`  Mac, matplotlib Agg, same orthographic camera, +Z up, no light; linear translating sRGB. All triangles are shown without simplification, the color of the edge is the middle of the three vertices. It's a preview of the original mix, not a baking of the texture. PNG 1120×1120.

| TRELLIS v1 | TRELLIS.2 512 |
|---|---|
| ![TRELLIS v1: top-up](trellis-vertex-color.png) | ![TRELLIS.2 512: top-up](trellis2-512-vertex-color.png) |

 v1 has more noticeable seams of boards, TRELLIS.2 512 has flatter color transitions and four hoops; this is a visual observation from this angle, not an assessment of the readiness of the game resource. Both results contain millions of triangles; further preparation of the impediments remains a separate task Blender.

 `sh scripts/content/mesh3d/check-generate.sh` — **9 passed  1,88 with**, without GPU/network, including saving current metadata until model completion;  Bash and `git diff --check` syntax passed. `assert_clean_imports()` it has been in both successful generations. There were no additional inferences and sids.
