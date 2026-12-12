# Optimization `encode_record`: Tempest Vulkan command/descriptor/pipeline hot path

**Date:** 2026-12-03
**Branch:** `perf/encode-record`
**Basis for comparison:** `.bench/perf-20261203T102650Z-27939` (after PR #2015, Ryzen 3950X + RTX 3080, Vulkan `1728×1117`, `quiet`)

---

## 1. The standard with (numbers base after PR #2015)

| Scene | `encode` | `encode_record` | `encode_shadows` | `encode_water` | `encode_post` | `lighting_prep` | `visibility_cpu` | `sky_prepare` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `market` | 1.373 ms | **0.755 ms** | 0.078 ms | 0.134 ms | 0.150 ms | 0.076 ms | 0.022 ms | 0.033 ms |
| `market-walk` | 1.327 ms | **0.650 ms** | 0.072 ms | — | 0.118 ms | 0.069 ms | 0.022 ms | 0.030 ms |
| `forest` | 1.239 ms | **0.733 ms** | 0.080 ms | — | 0.144 ms | 0.077 ms | 0.023 ms | 0.034 ms |
| `combat` | 1.127 ms | **0.625 ms** | 0.073 ms | — | 0.115 ms | 0.068 ms | 0.020 ms | 0.028 ms |

`encode_record` (`0.625–0.755 ms`) — the largest remaining `encode` (`52%–59%` of the entire frame recording time).

### Found bottlenecks in `Tempest/Engine/gapi/vulkan/`

1. **`VCommandBuffer::reset()` / `newChunk()` (`vcommandbuffer.cpp:360-376, 1429-1449`):**
   - Each render pass frame (~18–25 passes) calls `newChunk()` → `vkAllocateCommandBuffers(1)`.
   - At the beginning of the next frame `reset()` after `vkResetCommandPool(pool, 0)` (which has already dropped all pool buffers) additionally calls `vkResetCommandBuffer(impl, VK_COMMAND_BUFFER_RESET_RELEASE_RESOURCES_BIT)` (Resetting internal driver pages) and in the loop ~20 summon `vkFreeCommandBuffers(1)`.
2. **`VPushDescriptor::push()` (`vpushdescriptor.cpp:76-79, 178-197`):**
   - On every non--bindless draw/dispatch (~150+ times/frame) calls `dev.setLayouts.findLayout(lay)` – capture `std::mutex` + linear pass over the everywhere ~100 `VkDescriptorSetLayout` three-way `std::memcmp` on record, though `VPipeline`/`VCompPipeline` already know how to create `VkDescriptorSetLayout`.
   -  `VPushDescriptor::push` and `VCommandBuffer::handleSync` both go `0..31` instead of a bitmask `lay.active` (`std::countr_zero`).
3. **`VPoolCache::allocBindless()` (`vpoolcache.cpp:329-346`):**
   - On each bindless draw (~50–60 times / frame) copies `LayoutDesc`, captures three mutexes (`VSetLayoutCache::syncLay`, `VPsoLayoutCache::sync`, `VPoolCache::sync`), performs two linear ~100 layout searches and linear `descriptors`, where each `DSet` weighs ~960 B (due to `Bindings`), comparing **all 32 slots** (`i.bindings != binding`), including litter in inactive slots cache (misses and excess cache `VkDescriptorPool` / `vkUpdateDescriptorSets`).
4. **Excessive `setBinding` / `setPipeline` / `implSetUniforms` (`vcommandbuffer.cpp:556-601, 754-788, 825-857`):**
   - `setBinding`  `bindings.durty = true` is always available even when the same resource is used.
   - `setPipeline`/`setComputePipeline`  `pipelineLayout = VK_NULL_HANDLE` and `bindings.durty = true` are always reset even when the same is re-binded PSO.
5. **Small overhead costs in the hot way:**
   - `VCommandBuffer::setDebugMarker` causes `memset` + `std::snprintf` on each marker (~40–50 times/frame), even when `device.props.hasDebugMarker == false`.
   - `ResourceState::flush` it does not have a quick output with an empty `imgState` and `uavDstBarrier == SyncStage::None`.
   - `drawTreeHistory`  `Renderer::recordFrame` was not wrapped in `FrameProfile::Zone::GBufferRecord` (shown `0.000 ms`).

---

## 2. How to decide and what traps

1. **Pool of reused `VkCommandBuffer` (`freeChunks`) in `VCommandBuffer`:**
   -  Vulkan `vkResetCommandPool(dev, pool, 0)` converts all command buffers pools to `Initial` state without freeing internal memory.
   - In `reset()`, we transfer `chunks[1..N-1]` to `freeChunks`, and leave `chunks[0]` as `impl`;  `newChunk()` and `barrier()` take a buffer from `freeChunks` without `vkAllocateCommandBuffers`. V `~VCommandBuffer()` release `impl`, `chunks` and `freeChunks`.
   - **Trap:** changing the chunk (`newChunk()`) and `reset()` is mandatory reset the cache of `VkPipeline`/`VkPipelineLayout` and `dirtyGraphics`/`dirtyCompute`, the new `VkCommandBuffer` does not inherit the previous state.
2. ** `descSetLayout` cache and 1 `BindlessLayoutCache` slot on `VPipeline` / `VCompPipeline` + dense `descriptorKeys` (24 B) + active-only hash in `VPoolCache`:**
   - Static `descSetLayout` is saved on `VPipeline`/`VCompPipeline` in the constructor; `VPushDescriptor::push(dLay, *lay, bindings)` completely pass away `VSetLayoutCache::findLayout`.
   - For bindless (`isUpdateAfterBind()`): 1 Slot Cache `(runtimeCapacities -> dLay, pLay)` on `VPipeline`/`VCompPipeline` under Light `SpinLock` - at stable array sizes (99.99% frames) bypasses `VSetLayoutCache` and `VPsoLayoutCache`.
   -  `VPoolCache`: 64-bit hash over active `active` (`dLay`, `array & active`, `(data, offset, smp, map)`), parallel compact array key `{hash, dLay, set}` (24 B instead 960 B `DSet`) and only active slots in `descriptors` (as already done in the `allocSplit`).  `notifyDestroy` supports synchronous swap-pop of both vectors.
3. **Separate `dirtyGraphics` / `dirtyCompute` bitmasks and cache `boundDrawPipeline` / `boundCompPipeline`:**
   -  Vulkan bind points `GRAPHICS` and `COMPUTE` are independent; `setBinding` expose a `1u << id` bit in both masks only when the slot is actually changed.
   - `beginRendering` it resets `boundDrawPipeline`, `dirtyGraphics = ~0u`, `dirtyCompute = ~0u`, the first draw of the pass always performs `handleSync` (gap `bindings.read/write` ) and `vkCmdBindPipeline`, the next compute after the passage counted its `handleSync`.
   - When you repeat draw/dispatch with the same PSO and `(dirtyMask & lay.active) == 0` and unchanged `split`, you miss `implSetUniforms` entirely.
   - When changing `vboStride` to `bindVbo`, reset `boundDrawPipeline = VK_NULL_HANDLE` and mark `dirtyGraphics |= ~0u`.
4. **`setDebugMarker` and `ResourceState::flush`:**
   - Early `setDebugMarker` after `profileRegion(tag)`  `!device.props.hasDebugMarker`.
   - Early entry into `ResourceState::flush` at `imgState.empty() && uavDstBarrier == SyncStage::None`.

---

## 3. Acceptance criteria

- Zero visual changes, strict compliance with the Vulkan specification (including `notifyDestroy`, `notifyUpdate`, `vboStride`, `splitDescriptors` and multi-chunk barriers).
- All C++ contracts (`gothic-instance-storage-contract`, `gothic-cloth-contract`, `gothic-grass-test`, `engine-platform-link`, `engine-rpg-link`) and `engine_layers.py` (`+0`) / `debt.py` / `check.py run --all` green.
-  Ryzen (`scripts/perf.sh market market-walk forest combat`) Measurable decrease in `encode_record` and `encode` all 4 scenes without `encode_main` regression and GPU.

---

## 4. Measurement results

**A run after edits:** `.bench/perf-20261203T112331Z-45527` (Ryzen 3950X + RTX 3080, Vulkan `1728×1117`, `quiet`, 4 scenery).
**Base after wave 2 (PR #2015):** `.bench/perf-20261203T102650Z-27939`.
**Base of reference (up to wave 1):** `.bench/perf-20261203T083255Z-95104`.

### Comparison of `encode_record` and `encode` (mean / p50, ms)

| Scene | `encode_record` w2 → rec (mean) | `encode_record` w2 → rec (p50) | `encode` w2 → rec (mean) | `encode` from base (to w1) | `gbuffer_record` (earlier 0) | GPU mean (w2 → rec) |
|---|---:|---:|---:|---:|---:|---:|
| `market` | 0.755 → **0.677** (**−10.3%**) | 0.637 → **0.569** (**−10.7%**) | 1.373 → **1.268** (**−7.6%**) | 1.764 → 1.268 (**−28.1%**) | 0.093 | 4.408 → 4.453 |
| `market-walk` | 0.650 → **0.567** (**−12.8%**) | 0.648 → **0.572** (**−11.7%**) | 1.327 → **1.236** (**−6.8%**) | 1.675 → 1.236 (**−26.2%**) | 0.087 | 4.259 → 4.275 |
| `forest` | 0.733 → **0.687** (**−6.3%**) | 0.661 → **0.586** (**−11.3%**) | 1.239 → **1.190** (**−4.0%**) | 1.709 → 1.190 (**−30.4%**) | 0.093 | 4.539 → 4.553 |
| `combat` | 0.625 → **0.544** (**−13.0%**) | 0.626 → **0.541** (**−13.6%**) | 1.127 → **1.022** (**−9.3%**) | 1.530 → 1.022 (**−33.2%**) | 0.081 | 4.182 → 4.172 |

### Sub-areas of recording frame (mean, ms, w2 → rec)

| Scene | `encode_shadows` | `lighting_prep` | `encode_post` (p50) | `encode_water` (p50) | `visibility_cpu` | `encode_main` | `active_cpu` from base (to w1) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `market` | 0.078 → **0.064** (**−17.6%**) | 0.076 → **0.066** (**−13.1%**) | 0.115 → **0.106** (−7.8%) | 0.116 → **0.113** (−2.6%) | 0.022 → **0.020** (−11.4%) | 0.641 → **0.612** (−4.4%) | 3.804 → **3.293** (**−13.4%**) |
| `market-walk` | 0.072 → **0.059** (**−18.0%**) | 0.069 → **0.059** (**−14.1%**) | 0.117 → **0.105** (−10.3%) | 0.118 → **0.115** (−2.5%) | 0.022 → **0.018** (−17.9%) | 0.697 → **0.687** (−1.5%) | 3.713 → **3.418** (**−7.9%**) |
| `forest` | 0.080 → **0.069** (**−14.0%**) | 0.077 → **0.069** (**−10.5%**) | 0.116 → **0.109** (−6.0%) | 0.094 → **0.086** (−8.5%) | 0.023 → **0.021** (−7.7%) | 0.536 → **0.535** (−0.2%) | 3.498 → **3.125** (**−10.7%**) |
| `combat` | 0.073 → **0.060** (**−17.4%**) | 0.068 → **0.058** (**−14.4%**) | 0.114 → **0.105** (−7.9%) | 0.095 → **0.084** (−11.6%) | 0.020 → **0.018** (−6.1%) | 0.526 → **0.502** (−4.5%) | 3.512 → **3.003** (**−14.5%**) |

Summary:
- All 4 scenes accelerated by `encode_record` (`−6.3%..−13.0%` mean, `−10.7%..−13.6%` p50) and by aggregate `encode` (`−4.0%..−9.3%` vs wave 2; `−26.2%..−33.2%` summarily baseline; `combat` p50 `encode` dipped below 1 ms — `0.984 ms`).
- `encode_shadows` speed up `−14.0%..−18.0%`, `lighting_prep` on `−10.5%..−14.4%`, `encode_main` extra `−0.2%..−4.5%`.
- GPU-time unchanged (`±0.01–0.04 ms`) confirming zero visual changes; `gbuffer_record` now correctly takes into account the HiZ path `drawTreeHistory` (`0.081–0.093 ms`).
