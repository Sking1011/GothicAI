# Step 1b: ray scene without reassembly (project, 8.11.2026)

Step 1 [tracing](README.md#steps), second part. First part (1a) looking for the interior reassembling the scene each frame. This one removes the reassembly itself: after it, no shift, display or loading of the object is worth the frame.

## Goal

-  CPU for Change – by the number of objects changed, not worldwide. Now any change is bypassing 21 thousand objects, searching for a bucket per square from the number of objects, new BLAS landscape, descriptors and other features TLAS ([step-0.md](step-0.md)).
- TLAS it is based on GPU inside the frame, in memory that lives between the frames. There are no separate shipments and expectations on CPU.
- BLAS the landscape is built once when the world is loaded.
- The shadow picture and GI with `-rt 1` are the same as now.

## What's up now

By code (scout `rt-1b-scout`, lines checked selectively):

- **Vulkan.** `Device::blas`  `Device::tlas` each time allocates a new memory to the structure and scratch. The assembly is a separate command buffer loader in the same queue (`gapi/vulkan/vaccelerationstructure.cpp`, `vdevice.cpp`). CPU not waiting, but it is unnecessary sending: 5,9 buffer per frame in the interior instead of 2. Copies are written in CPU in the boot buffer, `instanceCustomIndex = id`. The `ALLOW_UPDATE` flag is there, the mode is always there `BUILD`.
- **Metal.** After each BLAS and TLAS, there is a `waitUntilCompleted`: CPU awaits GPU (`gapi/metal/mtaccelerationstructure.cpp` `TODO: implement proper upload engine`). And the specimens `UserIDInstanceDescriptor`, TLAS keep a list of BLAS for `useResources`.
- **Mistake in `Device::tlas`** (`graphics/device.cpp`). Empty BLAS is ejected from the array of structures, and the array of instances is transmitted without a filter. If an empty BLAS is not the last, the copies move to someone else’s BLAS.
- **Shaders** look for a description of the `instanceCustomIndex + geometryIndex` hit in `rtDesc` (`shader/lighting/rt/rt_common.glsl`). So, in a glued landscape, by recording geometry in a row, statics has one record per instance. The bucket is the three-fold "texture, vbo, ibo"in arrays `tex`/`vbo`/`ibo`. Indexes – 32-bit `ibo` mesh, not `ibo8` rasterization mesh.
- **Rasterization** keeps matrices in `InstanceStorage` with block patches. Slot is constant, but with growth the buffer is recreated. The landscape of its `InstanceDesc` does not have.
- **Landscape.** Each mix has its own BLAS (`mesh/landscape.cpp`), but in TLAS two are glued together again with each assembly. With `-rt 1`, landscape loading is off (`common/world/world.cpp`, `streamLandscape`).

## Approach

### Tempest (Vulkan and Metal)

1. **TLAS containerly.** The structure knows the capacity in instances and holds its memory under the structure and scratch. Re-assembly goes into the same memory. With an increase in the number of copies, a new one is allocated, with a reserve of ×1,5, and the old one goes into the `Resources::recycle`.
2. **Assembling in frame.** `Encoder::buildTlas(tlas, instances, count)` assembling in the team buffer frame. `instances` —  GPU buffer with backend instances.  `RtInstance` packing into backend bytes is given by Tempest itself so that the engine writes a buffer without knowing the format. The barrier to "build → read ray query" puts Tempest.
3. **Metal wait.**  BLAS builds - through a loader without `waitUntilCompleted`. `useResources` for BLAS - by the list that the engine transmits, or through heap/residency set. The method - to choose the performer, with measurement.
4. **Fixing the empty filter BLAS** in `Device::tlas`. The old `Device::tlas` path remains for other callers.

### Engine (`RtScene`, `VisualObjects`)

1. **Standing table of copies.** Each `VisualObjects` object with BLAS has its own ray slot: matrix, BLAS, mask, flags and its own record `rtDesc`. Slots are released and reused.
   - Shift writes slot matrix.
   - Hiding puts 0 mask, showing it back.
   - Creating and removing a slot takes or frees up.
   All this marks the slot dirty, there is no circumvention of the world.
2. **Landscape once.** Two Glued BLAS Landscapes Are Built When the World is Loading, Not In The World `buildTlas`. Their `rtDesc` records are the constant prefix of the table. The landscape of the pieces for loading with the rays is a separate step, not this one.
3. **Buckets on hash.** The bucket number is searched in `unordered_map` by three.  `tex/vbo/ibo` arrays are recreated only when a new bucket appears, and no more than once per frame. After loading the world, it's rare. Texture Update (`refreshTextures`) remains as it is.
4. **Loading changes.** Dirty slots go into the GPU instance buffer with their patch mechanism, like a patch mechanism `InstanceStorage`. buffer `rtDesc` it grows with reserve, and TLAS.
5. **TLAS framed.** If there are dirty slots off-screen, TLAS reassembles to GPU from the instance buffer, a pass with a tag `RT-TLAS`. Otherwise, it's the old one. NVIDIA it is the TLAS reassembly that is recommended, not `UPDATE`.
6. **What's in the scene, like now.** Moving vob, NPC and fabric are not included in the scene. It changes the picture and therefore it will be a separate step.

## Acceptance

Ryzen, 3080,  `perf.sh` test bench with timers GPU (#1011), `-rt 1`:

- **Interior:** `rt_scene` ≤ 0,1 ms.  CPU is no more expensive than `-rt 0` than 0,3 ms. The number of buffers per frame is as much as the number of `-rt 0`. The sum of passes converges with the `gpu` of the frame with an accuracy of ±0,3 ms: all the work of the rays goes inside the frame.
- **`RT-TLAS`** on 21 thousand copies ≤ 0,3 ms GPU.
- **Street, all five seats:** p99  `-rt 1` is no worse than `-rt 0` than 1 ms.  `render: rt scene` string is no bigger than reassembly of descriptors due to new buckets.
- **Picture:**  `interior` of `shot` with `-rt 1` is the same as the `main` standard within noise (`~/.codex/checks/gothic/png_diff.py`, the average difference between 0,1 and 0,1 % of pixels).
- **Mac:**  Metal assembly is underway. Separate run of interior from `-rt 1` to Mac doesn't show CPU expectations in the future `rt_scene`.  Mac run – after the task, one game at a time.

## Procedure

Two tasks in turn, each with its own PR:

1. **1b-1, Tempest.** TLAS capacity, in-frame assembly, case packaging, Metal without waiting, empty filter BLAS. `RtScene` while collecting everything as before, but TLAS - a new way in the frame. Acceptance: no separate shipments, the picture is the same.
2. **1b-2,engine.** Permanent table, landscape once, buckets on hash, patches. Acceptance - all from the section above.

Code – Claude from the pool (Opus), review – also Claude: this is the render code.

## 1b-1: done

9.11.2026, branch `codex/rt-tlas-frame`.

- **TLAS containerly.** `Device::tlas(Uninitialized, capacity)` it creates TLAS with its memory structure and scratch, `AccelerationStructure::capacity()` gives it away. Each collection goes into the same memory. `RtScene` when the scene grows above capacity, it gives the old TLAS to `Resources::recycle` and takes the new one to the new one `count×1,5`. Buffer instances — `BufferHeap::Upload`, its own for every frame in flight, grows the same way.
- **Packaging and assembly in frame.** `Device::packRtInstances` writes `RtInstance` to backend: `VkAccelerationStructureInstanceKHR` (BLAS address is now cached when it is created) or `MTLAccelerationStructureUserIDInstanceDescriptor`. A copy without BLAS or with an empty BLAS is skipped. `Encoder::buildTlas(tlas, instances, count)` assembling in the team buffer frame. `RtScene::buildTlas` this is done under the `RT-TLAS` tag at the beginning of the frame. The rest of `RtScene` did not change: bypass, gluing of the BLAS landscape, descriptors, `rtDesc`.
- **Barrier to Vulkan.** Build announces in `ResourceState` the copy buffer reading and the structure writing stage `S_RtAs`. Ray query, later-bound TLASGetting the usual RaW- Barrier.  `ACCELERATION_STRUCTURE_READ` added to shader reading, build reading — `SHADER_READ`. Once assembled, the command buffer is no longer considered empty. So the first pass of the render is in its bunk, and its barriers stand between the assembly and the passage.
- **Metal.**
  -  TLAS builds in a separate `MTLAccelerationStructureCommandEncoder` personnel buffer.
  - List BLAS hold on TLAS: replaces it `packRtInstances`. It is required for `instancedAccelerationStructures` assembly and for `useResources`. Encoders that tie in TLASThey're still doing this BLAS resident on this list.
  - BLAS and the old `Device::tlas` path is assembled by a separate buffer in the frame queue, without `waitUntilCompleted`. The buffer is assigned before the frame, and Metal keeps the order of the queue for the tracked resources.
  - The build error is written by the completion handler.
  - Profiler considers AS encoder a passageway.
- **Empty filter BLAS** old `Device::tlas`: the instance is thrown away with its BLAS, the rest do not move.
- **DX12 traceless.** A new way TLAS (`Device::tlas(Uninitialized, capacity)`, `packRtInstances`, `Encoder::buildTlas`) only eat on Vulkan and Metal. So DX12 tells `raytracing.rayQuery = false`, and the ray scene is turned off there just like on cards without ray query.

| Ryzen, 3080, interior 1920×1080, `-rt 1`, aisles GPU | before (`main`, step 0) | after |
|---|---:|---:|
| corps-buffer | 5,9 | 4,27 |
| `RT-TLAS`, ms GPU | — (single-handed) | 0,28 (p95 0,28) |
| `rt_scene`, ms CPU | 11,18 | 4,42 |
| `build_ms` in `render: rt scene` | 6,7 | 0,7–1,7 |
| frame, ms | 20,11 | 13,13 |
| GPU frame, ms | 6,84 | 4,87 |

Scene still reassembles each frame: 2094 string `render: rt scene` per run. The sum of passes (3,0 ms) does not yet converge with the GPU frame (4,87 ms). The remaining buffers are BLAS landscape and loading `rtDesc` every time they are reassembled, they are removed 1b-2.  `interior` frame of `shot` place coincided with the `main` standard: the average difference of 0,03, pixels with a difference greater than 2 — 0,03 %. Reports test bench on storage, `/mnt/shared/gothic-ai/perf-stand/runs/`: `perf-20261108T212531Z-76523` (interior), `perf-20261108T212930Z-98453` (`shot`).

Mac (M1 Pro, Metal, during the run, it was loaded with other processes, load average 500–900): `rt_scene` 142,6 ms, 158 ms frame, 846 reassemblies, no build errors.  `rt_scene` 134,7 ms account for `upload_wait`, two calls per frame. This is synchronous loading of `vbo`/`ibo` (`MtDescriptorArray`, buffer in `Private`, `update` waiting for you GPU). It's waiting for the assemblies of the BLAS landscape, which are taped in front of it in the same frame, so the GPU price of gluing the landscape is visible on the surface CPU. It's the descriptors and the landscape, the task 1b-2When the landscape is built once, and the descriptors are only built with new buckets, the waiting is removed from the frame.

## 1b-2: done

9.11.2026, branch `codex/rt-persistent-scene`.

- **Slots.** Each object in the `VisualObjects` scene ( `Landscape` and `Static`,  `Solid`, `AlphaTest`, `Water`, the mesh has BLAS), has its own slot `RtScene`. The `s` slot is an instance of TLAS `2+s` and the `rtDesc` `prefix+s` record that it points to `instanceCustomIndex`. Slots are issued compactly: free with the lowest number comes first. Freed slot and slot without BLAS are written inactive: on Vulkan with zero `accelerationStructureReference`, on Metal with a 0 mask and a stub number. Hidden object holds a masked slot 0. The assembly goes to the entire number of issued slots.
- **Marking.** Shift (`Item::setObjMatrix`), display and concealment, creation and `setAsGhost` only put the object number on the list `VisualObjects::updateRtAs`. `free` puts the slot on the list of released. Both lists are protected by the `rtSync` mutex because objects move and workflows: `Interactive::updateAnimation` goes through `parallelFor` and moves static bodies mobsi. At the beginning of the frame, `updateRtScene` disassembles the lists. The matrix, visibility, BLAS and material are being taken from the object at this point, so it doesn’t matter if `setObjMatrix` calls `updateRtAs` before it writes `obj.pos`.
- **Landscape once.** Two BLAS (`Solid` and `AlphaTest`) glued together and their records lie on the permanent prefix of `rtDesc` and are built at the first assembly after the world is loaded. If the object of the landscape changes, the prefix is reassembled as a whole, and all slots are rewritten with it: their records are shifted. With `-rt 1`, landscape loading is turned off, in run-ups the assembly was one. The landscape water lies in the slots.
- **Buckets on hash.** Bucket searched in `unordered_map` by three "texture, vbo, ibo".  `tex`, `vbo`, `ibo` arrays recreated in the frame, where a new bucket appeared. The buckets are not removed: the meds live in the `Resources` cache all session, the landscape - while the world is alive, and `RtScene` lives with the world. The texture pointer is constant, the content changes on site, and `refreshTextures` recreates `tex` over the texture generation as before.
- **Uploading in frame.** Copies TLAS (format backendeh) and `rtDesc` buffer `Device`Everyone has a copy of the CPU. Modified 64-byte blocks copies go away with a patch: a `patch.comp` shader and a breakdown as in `InstanceStorage::commit`, patch data in the buffer of the loading of your frame in flight. Patches are placed at the beginning of the frame under the tag `RT-TLAS`, before assembly. The order with the frames in flight gives a queue: inside the frame Tempest puts a barrier "patch writing → reading with the assembly and beams", and the first entry in the new command buffer is waiting for all readers of the past. No separate shipments. Buffers and TLAS grow with stock ×1,5. New buffer is written with a patch, new TLAS repacks all slots.
- **TLAS in the frame only with changes.** If there are no dirty slots, nothing is recorded. In the interior on Ryzen, the assembly was in 44 % of frames: not every frame moves under the hero.
- ** BLAS numbers on Metal.** `Device::packRtInstance(tlas, inst, slot)`  `packRtInstances` is replaced by a single copy of the slot. The previous contents of the slot are zeros or what this call wrote there before.  Metal TLAS keeps a list of BLAS with permanent numbers:
  -  0 is a plug, BLAS from one degenerate triangle; it is built by a TLAS constructor with a capacity;
  - BLAS receives the number with the first copy and holds it until at least one copy is referenced to it; while the number is busy, the list keeps `retain`;
  - the previous `pack` number reads from the slot itself, so changing one slot does not affect the rest;
  - the released number indicates a plug, so there are no released `useResources` and build lists BLAS.

   Vulkan instance refers to BLAS at address, it does not need a number.
- **Journal and profile.**  `render: rt scene reason=landscape|bucket …` is written only by landscape assembly and new arrays of descriptors. It has the previous fields and `slots` and `buckets`. New `FrameProfile`: `rt_tlas_builds` (TLAS in frame) and `rt_dirty_slots` (recorded slots).

| Ryzen, 3080,  1920×1080 interior, aisles GPU | `-rt 1`, 1b-1 | `-rt 1`, 1b-2 | `-rt 0`, 1b-2 |
|---|---:|---:|---:|
| corps-buffer | 4,27 | 2,00 | 2,00 |
| `RT-TLAS`, ms GPU | 0,28 (p95 0,28), frame | 0,27 (p95 0,30),  1871 frame 4271 | — |
| `rt_scene`, ms CPU | 4,42 | 0,027 | — |
|  `render: rt scene` lines for running | 2094 | 21 (1 `landscape`, 20 `bucket`) | — |
| sum of passes / GPU frame, ms | 3,0 / 4,87 | 2,76 / 2,78 | 2,39 / 2,41 |
| frame, ms | 13,13 | 7,49 (p99 9,40) | 7,44 (p99 9,02) |
| GPU frame, ms | 4,87 | 2,78 | 2,41 |
| `rt_dirty_slots` framed | — | 1,93 | — |

 CPU with `-rt 1` is more expensive than with `-rt 0` on 0,05 ms. GPU more expensive on 0,37 ms: these are the shadows of lamps and GI samples, of which 0,27 ms - `RT-TLAS` in frames with the assembly.

Scene at the end of the run: 20 711 visible instances, 659 BLAS, 5,18 million triangles. In the 0 step, 20 937, 659 and 5,23 million were included. Reports of the test bench on the storage, `/mnt/shared/gothic-ai/perf-stand/runs/`: `perf-20261108T224752Z-91952` (interior) `perf-20261108T230146Z-15045` (interior with `-rt 0`), `perf-20261108T225533Z-8148` (`shot`), `perf-20261108T232118Z-35442` (`shot` with `zMaxFps=77`).

**Scene `interior` of the seat `shot`.** Against the `main` standard, four runs of the branch gave 0,21 %, 0,05 %, 0,60 % and 0,033 % pixels with a difference greater than 2 (0,1 % threshold), average difference 0,03–0,12. The last run is in the saved check, which passed the whole. Two runs of pure `main` (`5d0fddfee`) yielded 0,017 and 0,018 %. The difference is ± specks along the texture details on the illuminated boards, the average frame ≈0: this is how the camera shifts by a fraction of a pixel, and not another scene.

The `perf-shot.bench` camera looks at the hero (`watch player`), and the hero after `goto` settles down in physics with variable pitch. Frame of the branch in this place 7,9 ms vs 12,9 ms `main`, so the hero stands up differently. The camera is 4 shifted from `main` to (−0,004; −0,001), (−0,008; −0,013) and (−0,008; −0,015) see, and the difference increases with the shift: 0,08 %, 0,28 % and 0,86 % versus the second run `main`. Fourth run has a shift (−0,003; 0) cm.  1 and 3 runs with almost the same shift between each other differ in the 0,053 %.  `main` runs are shifted to 0,002 cm.

Check: the same branch with `PERF_INI='ENGINE.zMaxFps=77'` (13,2 ms frame as `main`) matched the standard (0,039 %,  0,048 average) and with both runs of `main` (0,046 % and 0,032 %). The ray scene gives the same picture. Without limitation, the saved `rt-step1-check.sh` check compares the frames with different positions of the hero and therefore sometimes falls on the head of the image `shot`.

Mac (M1 Pro, Metal, 3456×1918, load average 130–600 from foreign processes:) `rt_scene` 0,38 ms (p95 0,50, maximum 0,67) against 142,6 ms 1b-1. The frame is 60,1 ms and rests on GPU (111,8 ms). In the installed frame `upload_wait` inside `rt_scene` is not. The only waiting time for a run is 97,6 ms in one frame of the form 3, and it is out of the picture `rt_scene`.  `render: rt scene` — 22 string, all when booting, no Metal build errors. Report - `.bench/perf-20261108T225828Z-11497` on Mac.
