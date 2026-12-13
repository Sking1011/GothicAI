# CPU Wave 11: Incremental `VCommandBuffer::handleSync`, fast `ResourceState` paths, beat-down SIMD in `slerp` and optimization `PfxObjects`/`PfxBucket`

- Date: 2026-12-05
- Branch: `perf/cpu-wave11` (from `origin/main` `9bd21918d`, after PR #2046 / CPU Wave 10, PR #2035, PR #2044 and PR #2047)
- The 24-hour parity standard (`dev-ubuntu`, headless): `.bench/npc-day-parity-20261204-101958/{npc-day.csv,npc-day-events.csv}`
- Runs to Ryzen RTX 3080:
  - `.bench/perf-20261205T052545Z-38549` (r1: with experimental `hsum4Exact` in `mixWeightedNonZero` and 4 threshold in the bucket `buildAllSsbo`)
  - `.bench/perf-20261205T055006Z-81921` (r2: without `hsum4Exact`, 16 threshold of buckets, experimental zero-copy `DrawClusters::patchClusters`)
  - `.bench/perf-20261205T061059Z-16544` (final: only confirmed improvements, `drawclusters.cpp` pumped to `main`)

## Goal

Remove the remaining invisible CPU overheads in Vulkan command records (`VCommandBuffer::handleSync`, `ResourceState`), 25-FPS skeletal interpolation (`animmath.h::slerp`) and the hot path of particles (`PfxBucket` / `PfxObjects`) at **zero visible simplifications** and **100 % byte-byte matching of 24 hour `npc-day-parity`**.

## What went into the final diff (7 files, +173 / −52 strings)

1. **Incremental `VCommandBuffer::handleSync` and fast tracks `ResourceState` (`vcommandbuffer.h/.cpp`, `resourcestate.cpp`):**
   - `handleSync` filters slots by `lay.active & (sync.read | sync.write)` (`shaderreflection.cpp:458` ensures that every `SsboRW` is marked in `sync.write`), o omitting read-only UBO/samplers/textures on each draw and compute dispatch.
   - For `PipelineStage::S_Graphics` added bitmasks `bindings.syncedRead` / `bindings.syncedWrite` (reset to `beginRendering`/`newChunk`/`reset`, cleaning the bit when changing the bidding in `setBinding`): on 2-m100- drawCalling a single render pass with unchanged bindless-binding `handleSync` comes beyond 2 instructions without bypassing and naming.
   -  `ResourceState::onUavUsage` added early output to the `read==I_None && write==I_None && !host`.
   -  `ResourceState::flush` at `imgState.empty()` (typical compute-dispatch barrier) both cycles are passed over `imgState` and `std::erase_if`;  `imgState` `std::erase_if` is called only when there is a transition to `ResourceLayout::Default`.

2. **100 % bit-bited SIMD (SSE2 / ARM64 NEON without FMA) in `animmath.h::slerp` and direct `_mm_storeu_ps`/`vst1q_f32` in `AnimSample::detail::normalizeQuat` (`animmath.h`, `animsample.h`):**
   - V `slerp` (25-FPS walking, Running and Fighting) clips vectored `cosTheta` precise-addition `((x*x + y*y) + z*z) + w*w`, nlerp (`cosTheta > 0.9995f`) and final linear combination `x*kx + z*kz`.
   -  `normalizeQuat` removed the intermediate stack `alignas(16) float out[4]` — the record goes directly to the `asset::Quat` (`{w, x, y, z}`).

3. **Optimization of `PfxBucket` and `PfxObjects` (`pfxbucket.cpp`, `pfxobjects.cpp`):**
   - In `PfxBucket::buildSsbo`, expensive libm `std::fmod(t, frames)` + `std::floor(f)` calls are replaced by an integer `ti = uint32_t(t); f0 = ti % decl.flipFrames; frac = t - float(ti)`, flipbook constants are carried out per cycle, and the extra first pass of `anyLive` over `block` is removed.
   -  `PfxBucket::preFrameUpdate` for `BufferHeap::Upload` SSBO is used in the straight-line `mappedData()` + `std::memcpy` + `flushMapped` (c fallback on `updateAsync`).
   -  `PfxObjects::preFrameUpdate` with a constant backpack in the slot (`pb.b == &i`, `decl` is immutable; when removing an empty bucket, the slot) cache is reset, copying of `PubDraw` fields and all calls are skipped `syncTex` (`tex`, `frames[]`, `trl`).

## What was checked and deliberately discarded by measurements

- **SIMD `hsum4Exact` in `AnimSample::mixWeightedNonZero` (`r1`):** 7 chain-chain `shufps`+`addss` slowed down 10-FPS clip `market` on `+4.5%` (`1.458 → 1.523 мс`); after-roll `r2` `market` returned `1.4515 мс (−0.4%)`,  `slerp` SIMD win in `combat` (`−4.8%..−5.8%`) is maintained.
- **Reducing the `PfxObjects::buildAllSsbo` parallelization threshold from 16 to 4 buckets (`r1`):** wakening pool for 4–12 small buckets added overhead;  16 threshold returned.
- **Alternating zero-copy entry in `DrawClusters::patchClusters` (`r2`):**  4 B in `p.indices.mappedData()` and 48 B in `p.data.mappedData()` mixed into two different PCIe Write-Combining buffer caused WC buffer thrashing and doubled `clusters_commit` (`0.0485 → 0.1083 мс`, `+123%`). After the `drawclusters.cpp` `clusters_commit` returned to baseline `main` (`0.0478 мс`;  `+0.011 мс` shift relative to Wave 10 caused PR #2047 in `main`, augmented `sizeof(Cluster)` with 32 up to 48 B).

## Measurements and conclusions

- In runs with comparable CPU P-state (`r1`/`r2`), target edits gave a reproducible local win:
  - `encode_record`: `−0.5% .. −3.5%`  `market`/`market-walk`/`combat` and up to `−11.5%` in `forest` (`encode_shadows −1.0%..−11.1%`, `gbuffer_record −0.4%..−5.4%`);
  - `npc_anim_simplified_far2_in` in `combat` (25-FPS clips `slerp`): `1.6192 → 1.5251 / 1.5410 мс (−4.8%..−5.8%)`, `npc_anim_full_far2_in`: `−4.2%..−7.4%`;
  - `pfx_prepare`: `−1.8%..−4.7%`  `market`, `market-walk` and `forest`.
- In the final run of `.bench/perf-20261205T061059Z-16544` (after the PR #2035/#2044/#2047 on `main`, GPU warm-up to 83 °C): `Active CPU` — `market 2.523 мс (−33.6% к Orig)`, `market-walk 2.486 мс (−33.0%)`, `forest 2.496 мс (−28.6%)`, `combat 2.163 мс (−38.4%)`; `draw_calls` — everything `94–104/кадр`.
- **Engineering output:**  16 waves after CPU optimizations active CPU in normal scenes (~600 NPC) is ~2.1–2.5 ms (in 3.3× below the 8.33 ms budget at 120 FPS, the frame completely rests on GPU 4.1–4.6)ms, and single micro-optimizations (~10–25 μs) are already below the threshold of interrun jitter P-state Ryzen (±2–3%). Next up is the high ROI - large-scale profile on 10k/100k/1M NPC or optimizing GPU-passes.

## Verification and parity

- 24- `npc-day-parity` on `dev-ubuntu` (`.bench/npc-day-parity-20261205-082528` and `.bench/npc-day-parity-20261205-090043`): **100 % byte-coincidence (`cmp` exit 0)** by `npc-day.csv` and `npc-day-events.csv` by reference `.bench/npc-day-parity-20261204-101958/`.
- Build macOS (`Gothic2Notr`, `engine-platform-link`, `engine-rpg-link`) + all 7 C++ contracts (included. `gothic-instance-storage-contract`, `gothic-render-rig-test` — 38 233) `engine_layers.py`, `debt.py` and `check.py run --all` (21 test).
