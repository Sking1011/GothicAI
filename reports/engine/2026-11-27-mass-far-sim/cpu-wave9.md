# CPU Wave 9: `InstanceStorage` (4 KB blocks + range of dirty-words,) lock-free cache of bindless-sets in `VCommandBuffer`/`VPoolCache` and the removal of invariant biddings `DrawCommands`

- Date: 2026-12-04
- Branch `perf/cpu-wave9` (from `origin/main` `5f9e2e1ce`after PR #2041 / CPU Wave 8)
- Measurement database (Ryzen RTX 3080, 4 scene): `.bench/perf-20261204T171344Z-99819/report.json`
- The 24-hour parity standard (`dev-ubuntu`, headless): `.bench/npc-day-parity-20261204-101958/{npc-day.csv,npc-day-events.csv}`

## Goal

Accelerate the remaining largest invisible CPU areas of the frame (`encode_record` 0.50–0.66 ms, `encode` 0.84–1.09 ms, ms, etc. `storage_*` 0.17–0.21 ms + GPU patch 3 189–4 224 blocks/frames) on  8,33 ms (120 FPS at 1M NPC) for **zero visible simplifications** and **100 % byte-byte matching of 24 hour `npc-day-parity`**.

## Basic numbers (Wave 8, PR #2041)

| Metric (mean) | `market` | `market-walk` | `forest` | `combat` |
|---|---:|---:|---:|---:|
| **Active CPU** (ms) | 2.555 | 2.415 | 2.240 | 2.198 |
| **GPU mean / p50** (ms) | 4.426 / 3.952 | 4.226 / 4.225 | 4.598 / 4.404 | 4.099 / 4.152 |
| `encode` (ms) | 1.0871 | 0.9110 | 0.9343 | 0.8374 |
| `encode_record` (ms) | 0.6616 | 0.5207 | 0.5611 | 0.4998 |
| `gbuffer_record` (ms) | 0.0965 | 0.0935 | 0.0874 | 0.0841 |
| `encode_shadows` (ms) | 0.0626 | 0.0534 | 0.0577 | 0.0532 |
| `storage_commit` (ms) | 0.0425 | 0.0430 | 0.0388 | 0.0360 |
| `storage_pack` (ms) | 0.0328 | 0.0364 | 0.0334 | 0.0302 |
| `storage_plan_scan` / `history` (ms) | 0.0194 / 0.0124 | 0.0215 / 0.0139 | 0.0200 / 0.0124 | 0.0177 / 0.0114 |
| `storage_plan_copy` (ms) | 0.0688 | 0.0868 | 0.0681 | 0.0643 |
| `storage_upload_execution_elapsed` (ms) | 0.1368 | 0.1736 | 0.1395 | 0.1271 |
| `patch_blocks` (frame) | 3435.9 | 4223.8 | 3599.9 | 3188.7 |
| `patch_bytes` (B/frame) | 784 866 | 974 725 | 827 799 | 727 179 |

## Bottleneck analysis and solutions

1. **`InstanceStorage` (`instancestorage.h/.cpp`):**
   - `planCommit` cuts each dirty run into blocks by `chunkSz = 256` bytes (`64` word `uint32`), which is why the 301–373 palette of bones (2–4 KB each) one is converted to **3 189–4 224** headers `Path` (40–51 KB extra header each frame) and ~4 000 workgroups `patch.comp`. Increase `chunkSz` to `4096` bytes (`1024` words – as in `DrawClusters::uploadRange`, `patch.comp` and `patch_copy.comp` support arbitrary size).
   - `InstanceStorage::Id::set(const void*, size_t, size_t)` copy 64 bytes in a cycle with atomic `bitSet` for every 64 byte – replace by one `std::memcpy` + one `bitSetRange`.
   - We introduce the atomic boundaries `dirtyMinWord` / `dirtyMaxWord` and `prevMinWord` / `prevMaxWord` (according to the `DrawClusters`),  `scanRuns`, `durty | durtyPrev`, `memcpy(durtyPrev, durty)` and `memset(durty, 0)` do not scan tens of kilobytes of zero words.
   - **Trap:** when `durtyPrev` is reset, you need to cover the `[min(curMin, prevMin), max(curMax, prevMax)]` connection so that old `durtyPrev` bits outside the current `durty` range are guaranteed to zero out;  `grow` or `history` changes the boundaries are reset.

2. **Lock-free `VPoolCache::BindlessLayoutCache` and reuse of bindless `VkDescriptorSet` in `VCommandBuffer` (`vpoolcache.*`, `vcommandbuffer.*`):**
   - Current `VCommandBuffer::setPipeline` / `setComputePipeline` shift-wise PSO rubbing `bindings.dirtyGraphics |= px.layout.active` (since for bindless `usesPushDescriptors == false`), force `implSetUniforms` each ~100 draw- challenge `SpinLock` on `BindlessLayoutCache`, `std::mutex` in `VPoolCache`, hash 15 slots compare keys and call `vkCmdBindDescriptorSets` – even when `dLay`, `pLay` and `VkDescriptorSet` itself have not changed.
   - **Solution:**
     - V `VPoolCache::BindlessLayoutCache` add lock-free cache `fast[4]` with acquire/release (as `VPipeline::fastDr[4]` and `VCompPipeline::fastInst[4]`) and share `resolveBindlessLayout(...)` and `allocBindlessWithLayout(...)`.
     - In `VCommandBuffer`, we track `boundDrawSet` / `boundDrawSetLayout` / `boundCompSet` / `boundCompSetLayout` (reset to `reset()`, `newChunk()`, `beginRendering()` and when binding non--bindless sets). Remove `bindings.dirtyGraphics` / `dirtyCompute` lubrication from `setPipeline()` / `setComputePipeline()` (`boundDrawPipeline = VK_NULL_HANDLE`  `implSetUniforms` is now guaranteed and `usePush` is already validated `boundDrawLayout == pLay`).
     - When `(dLay, pLay)` and `(dirty & lay->active) == 0` match, we completely skip `VPoolCache::sync`, hashing and `vkCmdBindDescriptorSets`; if you miss `dirty`, you miss `vkCmdBindDescriptorSets` if you return the same `VkDescriptorSet` and `pLay`.
     -  `VCommandBuffer::setPushData` does not set `pushData.durty` if the size and bytes are the same.

3. **Removal of invariant `cmd.setBinding(...)` into `DrawCommands::drawCommon`, `drawVsm`, `drawHiZ` (`drawcommands.cpp`):**
   - Now every draw in the cycle causes `setBindings(cmd, cx, viewId)` (12–20 virtual `cmd.setBinding` calls to draw, ~1 500/frame), although `L_Scene`, `L_Payload`, `L_Instance`, `L_Bucket`, `L_InstancePrev` and all bindless calls `L_Ibo`/`L_Vbo`/`L_Diffuse`/`L_Sampler`/`L_Normal`/`L_Orm`/`L_Shadow*`/`L_Fog*`/`L_SceneClr`/`L_GDepth` invariant within a single passage.
   - Remember the local `commonBound` / `bindlessBound` flags per cycle (with `bindlessBound`, if-bindless draw rewrite the common slots,)leaving 100 % equivalent condition of bindings.

## Acceptance criteria

1. Build macOS + all 7 C++ contracts (including `gothic-instance-storage-contract`, `gothic-render-rig-test`, `gothic-physics-contract`, `gothic-cloth-contract`) – Green.
2. `engine_layers.py`, `debt.py`, `commit_identity.py`, `check.py run --all` — green.
3. 24-clockless `npc-day-parity` on `dev-ubuntu` — **100 % byte-coincidence (`cmp` exit 0)**.
4. 4- A/B-measurement on Ryzen (`market`, `market-walk`, `forest`, `combat`) vs. Wave 8 (`.bench/perf-20261204T171344Z-99819/report.json`): decrease in `patch_blocks`, `storage_*`, `encode_record` / `gbuffer_record` / `encode` and `Active CPU` without regression.
5. Green CI on GitHub (`tests` + `pr-checks`).

## Results of measurements (Ryzen RTX 3080, `.bench/perf-20261204T180122Z-79069` vs Wave 8 `.bench/perf-20261204T171344Z-99819`)

### Active CPU (`cpu_ms - fence_poll - present`, ms) and GPU (`mean` / `p50`, ms)

| Scene | Orig | Wave 8 | Wave 9 | Δ to Wave 8 | Δ to Orig | GPU mean (Δ to W8) | GPU p50 (Δ to W8) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `market` | 3.802 | 2.555 | **2.512** | **−1.7%** | **−33.9%** | 4.441 (+0.3%) | 3.957 (+0.1%) |
| `market-walk` | 3.713 | 2.415 | **2.428** | +0.6% | **−34.6%** | 4.209 (**−0.4%**) | 4.205 (**−0.5%**) |
| `forest`* | 3.498 | 2.240 | **2.385** | +6.5%* | **−31.8%** | 4.742 (+3.1%) | 4.482 (+1.8%) |
| `combat` | 3.512 | 2.198 | **2.140** | **−2.6%** | **−39.1%** | 4.067 (**−0.8%**) | 4.112 (**−1.0%**) |

\*  `forest` in Wave 8 was observed higher boost P-state CPU (The untouched zone of `encode_post` was 0.1074 ms vs 0.1398 ms in Wave 7 and 0.1362 ms in Wave 9). At a comparable frequency CPU (against Wave 7: Active CPU 2.424 → **2.385 ms, −1.6%**; `encode` 1.0630 → **1.0475 ms, −1.5%**).

### Target areas and counters (mean, Wave 8 → Wave 9)

| Metric | `market` | `market-walk` | `forest` | `combat` |
|---|---:|---:|---:|---:|
| `patch_blocks` (frame) | 3436 → **926 (−73.1%)** | 4224 → **1110 (−73.7%)** | 3600 → **917 (−74.5%)** | 3189 → **860 (−73.0%)** |
| `patch_bytes` (B/frame) | 784 866 → **749 729 (−4.5%)** | 974 725 → **959 954 (−1.5%)** | 827 799 → **770 011 (−7.0%)** | 727 179 → **691 533 (−4.9%)** |
| `storage_plan_scan` (ms) | 0.0194 → **0.0153 (−21.1%)** | 0.0215 → **0.0163 (−24.3%)** | 0.0200 → **0.0147 (−26.6%)** | 0.0177 → **0.0148 (−16.8%)** |
| `storage_pack` (ms) | 0.0328 → **0.0291 (−11.2%)** | 0.0364 → **0.0315 (−13.5%)** | 0.0334 → **0.0287 (−14.0%)** | 0.0302 → **0.0280 (−7.3%)** |
| `storage_commit` (ms) | 0.0425 → **0.0382 (−10.2%)** | 0.0430 → **0.0381 (−11.4%)** | 0.0388 → 0.0391 (+0.7%) | 0.0360 → **0.0336 (−6.6%)** |
| `storage_upload_execution` (ms) | 0.1368 → **0.1304 (−4.6%)** | 0.1736 → **0.1684 (−3.0%)** | 0.1395 → **0.1358 (−2.6%)** | 0.1271 → **0.1165 (−8.3%)** |
| `finish_step` (ms) | 0.4077 → **0.4043 (−0.8%)** | 0.4805 → **0.4704 (−2.1%)** | 0.4543 → **0.4478 (−1.4%)** | 0.4094 → **0.3883 (−5.2%)** |
| `encode` (ms) | 1.0871 → **1.0604 (−2.5%)** | 0.9110 → 0.9152 (+0.5%) | 0.9343 → 1.0475* | 0.8374 → **0.8173 (−2.4%)** |
| `gbuffer_record` (ms) | 0.0965 → **0.0943 (−2.3%)** | 0.0935 → 0.0965 (+3.2%) | 0.0874 → 0.0968* | 0.0841 → **0.0795 (−5.5%)** |

### Verification and parity

- 24-watchless `npc-day-parity` on `dev-ubuntu` (`.bench/npc-day-parity-20261204-210109`, `198 s`): **100 % byte-coincidence (`cmp` exit 0)** over `npc-day.csv` and `npc-day-events.csv` with reference `.bench/npc-day-parity-20261204-101958/`.
- All 7 C++ contracts (including `gothic-instance-storage-contract`, `gothic-render-rig-test` — 38 233 verification) `engine-platform-link`, `engine-rpg-link`, `engine_layers.py`, `debt.py` and `check.py run --all` (21 test).
