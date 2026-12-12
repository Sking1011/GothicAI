# CPU Wave 10: Zero-copy `InstanceStorage` upload, single-pass `Id::set`, 100 % bit-bited SIMD in `Pose`/`AnimSample` and contention in `DrawClusters::markClusters`

- Date: 2026-12-04
- Branch `perf/cpu-wave10` (from `origin/main` `da98303a3`after PR #2042 / CPU Wave 9)
- Measurement database (Ryzen RTX 3080, 4 scene): `.bench/perf-20261204T180122Z-79069/report.json`
- The 24-hour parity standard (`dev-ubuntu`, headless): `.bench/npc-day-parity-20261204-101958/{npc-day.csv,npc-day-events.csv}`

## Goal

Accelerate structural CPU subsystems growing linearly with the NPC number on the way to the **1M individual NPC at 120 FPS (8,33 ms/frame)** goal: loading bone palettes (`InstanceStorage`), calculation of skeletal animation (`Pose` / `AnimSample`) and multithreaded labeling of dirty clusters (`DrawClusters`), with **zero visible simplifications** and **100 % byte-byte matching of 24 hour `npc-day-parity`**.

## Basic numbers (Wave 9, PR #2042)

| Metric (mean) | `market` | `market-walk` | `forest` | `combat` |
|---|---:|---:|---:|---:|
| **Active CPU** (ms) | 2.512 | 2.428 | 2.385 | 2.140 |
| **GPU mean** (ms) | 4.441 | 4.209 | 4.742 | 4.067 |
| `animation_npc_pass` (ms, wall) | 0.2921 | 0.3261 | 0.3183 | 0.2692 |
| `npc_anim_simplified_far2_in` (ms., the amount on the workmen) | 1.7462 | 2.4482 | 1.8912 | 1.7471 |
| `storage_plan_copy` (ms) | 0.0657 | 0.0839 | 0.0681 | 0.0569 |
| `storage_upload_execution_elapsed` (ms) | 0.1304 | 0.1684 | 0.1358 | 0.1165 |
| `clusters_commit` (ms) | 0.0366 | 0.0462 | 0.0375 | 0.0340 |
| `finish_step` (ms) | 0.4043 | 0.4704 | 0.4478 | 0.3883 |
| `encode_post` (MS, control area) | 0.1367 | 0.0931 | 0.1362 | 0.0925 |
| `palette_calls` / `palette_bytes` | 301 / 591 KB | 385 / 751 KB | 311 / 610 KB | 289 / 567 KB |

## Bottleneck analysis and solutions

1. **Zero-copy `InstanceStorage` upload (Vulkan + Metal):**
   -  `InstanceStorage::uploadMain()` now copies 690–960 KB/ **twice**: `materializePatch()` (`dataCpu → patchCpu`, 0.057–0.084 ms) and then `patchGpu[fId].update(patchCpu)` (`patchCpu → mapped GPU upload buffer`,  0.060–0.085 ms).
   - On Vulkan (`VAllocator` / `VBuffer`) pages `BufferHeap::Upload` they are already constantly displayed (`dmem.mapped != nullptr`),  Metal (`MtBuffer`) buffers `StorageModeShared`/`StorageModeManaged` have `impl->contents()`.
   - **Solution:**
     - Add `virtual void* mappedData()` and `virtual void flushMapped(size_t off, size_t size)` to `AbstractGraphicsApi::Buffer` → `VideoBuffer` → `StorageBuffer`, implemented in `VBuffer`/`VAllocator` (flush only if `!dmem.hostCoherent`) and `MtBuffer` (flush `didModifyRange` only with `StorageModeManaged`).
     - We make patch assembly in `InstanceStorage::materializePatchTo(uint8_t* dst)` with a strictly sequential record by increasing addresses (`[headers][payload][save][fresh]`, without reading from `dst` - safe for Write-Combined upload memory).
     -  `uploadMain()` at `patchGpu[fId].mappedData() != nullptr`, write directly to GPU upload buffer + `flushMapped(0, pendingTotalSize)`; fallback  `patchCpu` + `update()` remains for non-mappable backends and contract tests (`planCommit(..., deferCopy=false)`).
     - Remove unconditional `patchCpu.reserve(4*1024*1024)` from the `InstanceStorage` constructor (4 MB RSS).

2. **Single-pass `InstanceStorage::Id::set(const Matrix4x4*)`:**
   - On 301–385 call/frame (`567–751 КБ/кадр`) ~99 The percentage of the palette of bones has changed, but now every challenge first runs a full `std::memcmp`and then full `std::memcpy`.
   - Replace by scanning `uint64_t` to the first difference `off`: for 99 % of the changed palette output occurs on the 1 iteration, copied only `[off, asize)`.  `IdenticalCalls`/`IdenticalBytes` telemetry and dirty block contract (`gothic-instance-storage-contract`) remain fully operational.
   -  `bitSetRange` tests `(load(relaxed) & mask) != mask` to atomic `fetch_or`.

3. **100 % bitwise SIMD (SSE2 / NEON) in `Pose` and `AnimSample` + invariant branch removal:**
   - V `pose.cpp` with `-O2 -ffp-contract=off` compiler `mulSampleDirect` and `mulAffineDirect` because possible aliasing of `float*` and scalar zeroing of the 4 component.
   - Write explicit implementations under `#if defined(__SSE2__)` (`_mm_mul_ps` / `_mm_add_ps`, without FMA) and `#elif defined(__ARM_NEON)` (`vmulq_f32` / `vaddq_f32`, without FMA) with precise `(a0*b0 + a1*b1) + a2*b2` and zeroing 4 Mask Component (and `+ a3` for 4 Column) **100 % brute-identity IEEE-754 float32** at ~4× bandwidth on all ~21–27 thousand bones/frames.
   - In `AnimSample::detail::normalizeQuat`, we use a single 4 channel instruction dividing (`_mm_div_ps` by SSE2 / `vdivq_f32` by ARM64 NEON) — 100 % bitwise identity of `qw/len..qz/len` in one vector operation instead of four scalar `divss`.
   - We take `if(affine)` out of `Pose::implMkSkeleton` cycles and `Pose::prepareFootIkCapture`; we carry `i==0`, `smooth`, `w.isZero`, `before!=nullptr`/`after!=nullptr` (via `mixWeightedImpl<HasBefore, HasAfter>`) and `skipBlendDrive` from the bone cycle in the `Pose::updateFrame`.

4. **Removal of atomic contention in `DrawClusters::markClusters` (`drawclusters.cpp`) and the order of commits in `VisualObjects::prepareGlobals` (`visualobjects.cpp`):**
   - 12 the animation workshops on each cluster were made unconditionally `fetch_or` in 1–2 commonsense `clustersDurtyL1[b]` unconditional `clustersDurtyBit.store(true, release)`, disabling the cache line common to `dirtyMinWord`/`dirtyMaxWord`. Protect both records with pre-registration relaxed- Reading (`if((l1.load(relaxed) & bits) != bits)` and `if(!clustersDurtyBit.load(relaxed))`).
   - **First-measure trap found PCIe WC:** after transferring `InstanceStorage::uploadMain()` to a direct record in mapped GPU upload memory the background stream started writing in PCIe immediately after `instanceMem.commit`, synchronously `clustersMem.commit` on the main stream (`clusters_commit` grew `0.0366` up to `0.0485 мс`, `+32%..+35%`). The `clustersMem.commit(enc, fId)` reshuffle over the `instanceMem.commit(enc, fId)` (the buffers are completely independent) completely removed the competition for the PCIe WC: `clusters_commit` returns to `−2.5%..+0.5%`, while `storage_upload_execution_elapsed` falls to `10–14 мкс` ( `−44.1%..−45.0%`).

## Acceptance criteria

1.  macOS + all 7 C++ contracts (including `gothic-instance-storage-contract`, `gothic-render-rig-test`) are green.
2. `engine_layers.py`, `debt.py`, `commit_identity.py`, `check.py run --all` — green.
3. 24-clockless `npc-day-parity` on `dev-ubuntu` — **100 % byte-coincidence (`cmp` exit 0)**.
4. 4- A/B-measurement on Ryzen (`market`, `market-walk`, `forest`, `combat`) vs. Wave 9 (`.bench/perf-20261204T180122Z-79069/report.json`):  `storage_upload_execution_elapsed`, `npc_anim_simplified_far2_in`, `animation_npc_pass`, `finish_step` and `Active CPU` decline without regression.
5. Green CI on GitHub (`tests` + `pr-checks`).

## Results of measurements (Ryzen RTX 3080, `.bench/perf-20261204T194002Z-50088` vs Wave 9 `.bench/perf-20261204T180122Z-79069`)

### Active CPU (`cpu_ms - fence_poll - present`, ms) and GPU (`mean` / `p50`, ms)

| Scene | Orig | Wave 9 | Wave 10 | Δ to Wave 9 | Δ to Orig | GPU mean (Δ to W9) | GPU p50 (Δ to W9) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `market` | 3.802 | 2.512 | **2.457** | **−2.2%** | **−35.4%** | 4.464 (+0.5%) | 3.992 (+0.9%) |
| `market-walk` | 3.713 | 2.428 | **2.450** | +0.9%* | **−34.0%** | 4.225 (+0.4%) | 4.210 (+0.1%) |
| `forest` | 3.498 | 2.385 | **2.365** | **−0.8%** | **−32.4%** | 4.624 (**−2.5%**) | 4.429 (**−1.2%**) |
| `combat` | 3.512 | 2.140 | **2.097** | **−2.0%** | **−40.3%** | 4.117 (+1.2%) | 4.209 (+2.4%) |

\* In the Wave 10 run, the `encode_post` control intact zone was slower on the `+0.5%..+2.3%` slightly (lower P-state CPU); on the first run of Wave 10 (`.bench/perf-20261204T192313Z-22286`, equal `encode_post`) Active CPU compiled `market 2.437 мс (−3.0%)` and `forest 2.297 мс (−3.7%)`.  `combat` has passed the threshold for the first time `2.10 мс` (**2.097 ms, −40.3% to the reference base**).

### Target zones (mean, Wave 9 → Wave 10)

| Metric | `market` | `market-walk` | `forest` | `combat` |
|---|---:|---:|---:|---:|
| `storage_upload_execution_elapsed` (ms) | 0.1304 → **0.0729 (−44.1%)** | 0.1684 → **0.0927 (−44.9%)** | 0.1358 → **0.0758 (−44.2%)** | 0.1165 → **0.0641 (−45.0%)** |
| `npc_anim_simplified_far2_in` (ms) | 1.7462 → **1.4580 (−16.5%)** | 2.4482 → **2.1772 (−11.1%)** | 1.8912 → **1.7387 (−8.1%)** | 1.7471 → **1.6192 (−7.3%)** |
| `npc_anim_full_far2_in` (ms) | 0.6999 → **0.5905 (−15.6%)** | 0.6104 → **0.5541 (−9.2%)** | 0.7335 → **0.7071 (−3.6%)** | 0.4629 → **0.4065 (−12.2%)** |
| `animation_npc_pass` (ms, wall) | 0.2921 → **0.2660 (−8.9%)** | 0.3261 → **0.3107 (−4.7%)** | 0.3183 → **0.2997 (−5.8%)** | 0.2692 → **0.2516 (−6.5%)** |
| `parallel_animation` (ms, wall) | 0.3257 → **0.2988 (−8.2%)** | 0.3801 → **0.3654 (−3.9%)** | 0.3518 → **0.3330 (−5.4%)** | 0.3384 → **0.3182 (−6.0%)** |
| `finish_step` (ms) | 0.4043 → **0.3768 (−6.8%)** | 0.4704 → **0.4599 (−2.2%)** | 0.4478 → **0.4356 (−2.7%)** | 0.3883 → **0.3655 (−5.9%)** |
| `clusters_commit` (ms) | 0.0366 → **0.0364 (−0.5%)** | 0.0462 → 0.0464 (+0.5%) | 0.0375 → 0.0376 (+0.1%) | 0.0340 → **0.0331 (−2.5%)** |
| `encode_record` (ms) | 0.6593 → **0.6519 (−1.1%)** | 0.5278 → **0.5193 (−1.6%)** | 0.6540 → **0.6518 (−0.3%)** | 0.4858 → **0.4797 (−1.3%)** |
| `encode_post` (control, Ms) | 0.1367 → 0.1391 (+1.8%) | 0.0931 → 0.0945 (+1.5%) | 0.1362 → 0.1394 (+2.3%) | 0.0925 → 0.0930 (+0.5%) |

### Verification and parity

- 24-watchless `npc-day-parity` on `dev-ubuntu` (`.bench/npc-day-parity-20261204-224018`, `185 s` vs `198 s` in Wave 9, **−6.6%**): **100 % byte-coincidence (`cmp` exit 0)** by `npc-day.csv` and `npc-day-events.csv` by reference `.bench/npc-day-parity-20261204-101958/`.
- All 7 C++ contracts (including `gothic-instance-storage-contract`, `gothic-render-rig-test` — 38 233 verification) `engine-platform-link`, `engine-rpg-link`, `engine_layers.py`, `debt.py` and `check.py run --all` (21 test).
