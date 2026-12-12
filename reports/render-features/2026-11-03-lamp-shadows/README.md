# Shadows of torches and lanterns without trace: a study (3.11.2026)

 2 [schedule](../../../docs/graphics-plan.md) step, first item. Tracing in the frame is turned off with 28.10 (`-rt 0`), so now the light of the spot lamps passes through the walls, and NPC does not cast shadows from the torch. At night and indoors, this is the biggest gap with the modern picture.

## Reference

- **There is a shadow in everything that stands between the lamp and the surface:** walls, beams, furniture, people. Light does not pass through the wall into the next room.
- **Softness sets the size of a flame.** Penumbra width w ≈ S·(d₂ − d₁)/d₁, where S is the size of the source d₁ — distance to the damper d₂ — surface:
  - flame S ≈ 6–8 cm; man in 1 m from the torch, wall in 3 m → penumbra ≈ 12–16 cm;
  - candle behind the flashlight glass, S ≈ 1,5 cm → shadow is almost sharp; the lantern cell is already drawing (`cookie`);
  - brazier or fire, S ≈ 0,5 m → shadow soft, penumbra about a meter.
- **The flame breathes**, 2–10 Hz ([fire](../../engine/2026-11-01-fire-rendering.md)), and the shadow moves a little with it. It's later, not in the first step.

## How other projects handle this

- **The shadow of a point lamp - six faces of a cube.** So its price goes up with the number of lamps. All engines keep a budget: shadow gets a few nearby or important lamps, the rest shine without shadow.
- **The main lever is the cache.** The static world is drawn into the lamp's shadow once and redrawn only when the lamp or geometry has moved. Only moving objects are placed on top of it. They do:
  - UE5 VSM — pages cached, cache "makes shadows of point lamps available" ([Epic: movable-lamp](https://dev.epicgames.com/documentation/en-us/unreal-engine/movable-light-mobility-in-unreal-engine), [VSM in Fortnite](https://www.unrealengine.com/en-US/tech-blog/virtual-shadow-maps-in-fortnite-battle-royale-chapter-4));
  - Unity HDRP  Flax is a separate cached atlas for point lamps and a copy of statics in a dynamic atlas each frame ([Flax](https://docs.flaxengine.com/manual/graphics/lighting/shadows.html)).
- **Pitfalls:**
  - when many lamps cross, the price of a pixel increases;
  - long-distance lamps with one page are drawn in a circle;
  - lack of a pool of pages gives a flash ([forum Epic](https://forums.unrealengine.com/t/virtual-shadow-and-local-lights-performance/677724)).

## Our engine's capabilities

Code-checked. Shaders `virtual_shadow/` and `rtsm/` - upstream OpenGothic, we have them not changed from the transfer to monorepo;  VSM only had a mask of fog (31.10).

| | VSM (`-vsm 1`) | RTSM (`-rtsm 1`) |
|---|---|---|
| Purpose | virtual depth-atlas 8192², page 128 px: sun (clipmaps) and faces of lamp cubes | software rasterization of slugs in compute on screen tiles |
| lampshade |  `light.frag` with `-DVIRTUAL_SHADOW`: `cookie` and PBR masks of their materials (`light_vsm_orm`) are saved | substitute `drawLights` by its passage (`renderer.cpp`, early exit:)no `cookie`no PBRThe sun doesn't N·L |
| Sunshine | `vsm_direct_light.frag` — **materialless**: lambert is albedo, there is no `_orm` variant | not yours, either PBR |
| Filter | one `texelFetch`, shadow sharp and stepwise; cascades now have `textureGather` with 4 points | — |
| Limits | up to 42 lamps in 16×16 tile, otherwise the entire tile has no shadows; layout takes the first 1024 page records, the lamps go after the sun and fall out first; facets ≤ 512², by LOD screen | no lamps; with a shortage of 64 MiB, the slabs fall out, the tiles show a blue cage |
| Cash | no: tables and atlas are cleaned every frame, everything is drawn again | no |
| Memory | +530 MB on Ryzen, +1,1 GB on M1 ([measurement 18.10](../2026-10-18/README.md)); two cluster buffers on 256 MiB | +0,5 GB M1 |
| Cost |  3080 ≈ +0,3 ms GPU at one point during the day;  M1 FPS above silence (replaces cascades) | ≈ same |
| Screen rubbish |  `drawInt` counters under `#if 1` in `vsm_direct_light.frag` - always drawn | no |
| streaming | keep on; only the loaded geometry falls into the shadow | same |
| Flag | `-vsm`, "debug only" in `commandline.cpp` | `-rtsm`, same |

**Choice — VSM.** It keeps our shader of masked lamps and PBR of its materials and drives the sun and lamps in one system. RTSM it would throw both away, and the overflow shows a blue cage.

## What is missing VSM before silence

1. **The Sun with its Materials.**  VSM is transferred to `direct_light.frag` as another type of shadow (`-DVIRTUAL_SHADOW`, plus `_orm`). The sun then illuminates GGX and ORM in the same way as with the cascades. A separate `vsm_direct_light.frag` remains only for debugging, the counters leave the frame for the magazine or Marvin.
2. **Soft shadow.**
   - Lamps: PCF inside the block of the face (it is solid, up to 4×4 pages), rotated by the frames of the sample - TAA will smooth them out. Filter radius - from the size of the source by type of lamp (torch, lamp, brazier) and from d₂ − d₁, piece simplified PCSS.
   - The Sun: Not worse than the current cascades.
   - Sloping shift against "'acne'".
3. **Limits.** Measure overflow of tiles and pool on the night harbor and in the interior (`perf-harbour-night`, `perf-interior`). If overflowing - lamps in importance (proximity, brightness), not in order, and the ceiling pool under the 3080.
4. **Memory.** Cluster buffers on 256 MB – cut to measured need.
5. **Cash statics** — only if the 3080 with 1440p budget. Otherwise, it's the next step, for the sake of Mac.
6. **Enabling.** `-vsm` by default on all platforms, `-vsm 0` is off. Remove the mark "debug only".

## Acceptance

- **Clips**, night: harbour by the roasts, interior with torches, NPC passes by torch. We see that light does not pass through walls, people and furniture have shadows, penumbral shadows in the size of flames, shadows do not blink or jump when the camera moves.
- **"Couples of | VSM"Cascades in the afternoon:** market and port with their own materials (barrels, crates, houses). The glare and color of their materials do not change, the shadows of the sun are no worse.
- **Cost:** `scripts/perf.sh harbour-night interior market` on Ryzen, 1440p, GPU mean and p95 before and after. The budget of lamp shadows is no more than ~1 ms per 3080. Mac — separately, for his preset.
- **Type** accept clip-wise.

 1–4 and 6 steps – one PR performer on a Claude (pool visual work, review Claude). Step 5 - based on the results of measurement.
