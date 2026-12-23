# Dynamic render scale, step 1

2026-12-22. Status: implemented on Vulkan, **off by default**. The first run on an RTX 3080 found two faults: the timer counted the wait for the screen (fixed below, not measured again yet), and a change of the scale stalls two frames (open). Not accepted by view.

## Goal

Keep the GPU time under a target by drawing the scene smaller only where the view is heavy. Our TAAU makes the frame of the screen's size. A light view must stay sharp and a change of the scale must not cost a visible stall or restart the picture.

## Reference

Measured on an RTX 3080 at 2560×1440 with 1 024 spruces ([V4 branch](https://github.com/kaifaty/GothicAI/blob/c2b5822cb/reports/engine/2026-12-12-nanite-voxels-v4/README.md), card foliage, GPU P50 in ms).

| View | 1.0 | 0.75 | 0.5 | Constant share at 1.0 | 0.75 predicted from the ends |
|---|---:|---:|---:|---:|---:|
| Run through the forest | 22.86 | 17.18 | 12.90 | 0.42 | 17.1 |
| Inside | 24.55 | 17.97 | 12.72 | 0.36 | 17.7 |
| 300 m | 10.13 | 8.25 | 5.33 | 0.37 | 7.3 |

The time is close to `a + b·scale²`, so the controller predicts the level instead of trying the neighbours. The 300 m view is off by about 1 ms. The native frame there has no TAAU, which costs 0.2–0.3 ms more than TAA at these scales. The rest is not explained.

## What stood in the way

`Renderer::resetViewport` waited for the GPU and rebuilt everything, including the shadow atlas with its static cache and the TAA history. Changing `OPENGOTHIC_RENDER_SCALE` at run time would have stalled the frame and restarted both.

## What is built

- [`dynamicscale.h`](../../../OpenGothic/common/graphics/dynamicscale.h) is the controller, without a device or a clock. Levels are 1/2, 7/12, 2/3, 3/4 and 5/6 of the frame, starting at 2/3, the share accepted by view on 2026-11-15.
  - **Down.** The median of 12 frames is over the target by 3 %, or of 5 frames by 25 %. It jumps straight to the level predicted to fit.
  - **Up.** One level at a time, after 2 s in which the next level is predicted to fit. If the scale drops within 8 s of going up, the next wait doubles, up to 32 s.
  - **No relief.** If a step down leaves the time unchanged, it was not the pixels: the controller restores the sharper level and pauses for 15 s, doubling up to 120 s. It was meant for a wait for the screen inside the timer. The timer no longer counts that wait, so this is a second line of defence.
  - Camera cuts drop the collected samples.
- [`renderer_scale.cpp`](../../../OpenGothic/common/graphics/renderer_scale.cpp) allocates the targets of the internal size. A change of the scale alone replaces only them. Old targets go to the recycle bin of the frame slot, without `waitIdle`. The TAAU history, VSM atlas and cache, and UI depth are kept.
- For one frame after a change TAAU has no previous input depth or colour box, so the disocclusion test is skipped for that frame. SSAO, clouds, reflections and tree Hi-Z history start over.
- `Encoder<CommandBuffer>::measureGpuTime` and `Device::lastGpuTime` in Tempest add up to four timestamps per frame, also in ordinary builds. The result is read when the command buffer is recorded again, without waiting. The wait for the screen's image is taken out ([below](#first-run-on-an-rtx-3080)).

## Limitations

- Vulkan only. Metal and DirectX 12 have no timer behind `lastGpuTime`, so with the switch on the scale stays at 2/3.
- Old and new targets coexist for up to two frames. The main ones take about 90 bytes per pixel, roughly 230 MB at 5/6 of 1440p, plus effect histories.
- The 7.5 ms default assumes 120 FPS with a margin. For 60 FPS set `dynamicScaleMs` to about 14.
- A scene too heavy at one half stays over the target.

## Verification

`gothic-taa-test` (`dynamicScaleMath`) simulates light, heavy and swinging loads, spikes, a scene that never fits and a time pinned to a 60 Hz screen. Removing the no-relief rule or the growing wait makes it fail.

The standalone island ran on a software Vulkan driver (llvmpipe, 480×270, `OPENGOTHIC_MS=0`) with the validation layer. This checks the change itself, not the speed.

- The timer returned times and the scale changed both ways. There the time hardly depends on the pixels, so the no-relief rule restored 2/3 as intended.
- In motion the scale was forced to alternate between 2/3 and 1/2 every 10 frames, in a temporary build. The difference from a run fixed at the same scale, as mean absolute error out of 255 over five changes:

| Frames after the change | History kept | Full `resetViewport` |
|---|---:|---:|
| 0 | 0.54–0.69 | 0.90–1.18 |
| 1 | 0.40–0.52 | 0.79–0.99 |
| 5 | 0.16–0.20 | 0.21–0.27 |
| 9 | 0.07–0.09 | 0.08–0.11 |

![The frame before a change from 2/3 to 1/2 and the two after it: fixed 2/3, history kept, full reset](change.jpg)

- The validation layer reports four images in an undefined layout after each change, five with a full reset. Not traced to the passes yet. No other message appeared.

With the switch off, 25 frames in motion are bit-identical to the renderer before this change, both at the full resolution and with TAAU at 2/3.

Not checked: mesh shaders (the software driver's compiler fails on them, also at a fixed scale), async compute, ray tracing and GI, Metal and DirectX 12 builds, the game itself.

## First run on an RTX 3080

Windows, 2560×1440 on a 120 Hz screen, `perf-market-walk`, one warm-up and A/B/B/A of eight-second views: fixed 2/3 against the dynamic scale with a target of 7.5 ms.

| | Fixed 2/3 | Dynamic |
|---|---:|---:|
| FPS | 117.97 | 118.38 |
| GPU time reported, P50 | 8.24 ms | 8.24 ms |
| Longest frame | 15.80 ms | 24.16 ms |
| Frames over 16.67 ms | 0 | 13 |

**The timer counted the screen.** In two of the four views the GPU time stood at 8.31 ms, one period of 120 Hz, at every scale. The excess was in `Clouds-resolve`, the last pass before asynchronous compute joins: 3.9 ms there, 1.6 ms in the lighter case. All passes but that one took 4.4–4.7 ms at 2/3. `VDevice::submit` made the whole rest of the frame wait for the swapchain's image, although only tonemapping and the UI draw into it. The controller took the wait for load and changed the scale nine times in a run.

Now only the command buffers from the first pass into the swapchain wait for its image. Timestamps on both sides of that point measure the wait, and `lastGpuTime` leaves it out. The pass profile shows it as `Swapchain-wait`. The total `gpu_ns` of the profile still contains it, as in all earlier reports. A side effect to measure: the GPU does the rest of the frame earlier instead of standing still.

**A change of the scale stalls twice.** The frame of the change took 2.0–2.9 times its neighbours: 10–17 ms of encoding, against 1.5–1.8 ms, while the new targets are allocated. Two frames later freeing the old ones takes 6–15 ms more. That breaks the limit of 1.5 set below. The remedy is to keep the targets of recently used levels, at the cost of video memory. Not done.

## Verification of the timer

Software Vulkan, 480×270 in a real window. A shim held the second part of each submission back, as a late screen would. The controller reported 290 ms of GPU work with no delay, 297 ms with 400 ms and 304 ms with 1 000 ms. In a small program on the engine's graphics library, built with the frame profile, a screen late by 200 ms gave 201 ms of `gpu_ns`, about 175 ms of it in the `Swapchain-wait` row, and 27 ms from `lastGpuTime`, against 29 ms with the screen in time. Synchronization validation gives the same 128 messages as the renderer before the change. Eight frames drawn without a window are bit-identical, but those never reach the swapchain. The path with asynchronous compute was not run here: the software driver has one queue.

## Next: RTX 3080

1. **Speed.** `perf-trees`, `perf-market-walk` and `highpoly-nanite` in A/B/B/A order, fixed `OPENGOTHIC_RENDER_SCALE=0.6667 OPENGOTHIC_UPSCALE=taau` against `OPENGOTHIC_DYNAMIC_SCALE=1`. Compare GPU and frame P50/P95/P99 and the lines `render: dynamic scale A -> B` in the log.
2. **Stall.** Full frame time of the frames next to a change. Accept if none is longer than 1.5 times its neighbours. Failed on the first run: keep the targets of recent levels, then measure again.
3. **View.** A clip from the meadow into the forest and back. Look for a visible jump of sharpness, trails behind figures on the frame of the change, and clouds or reflections starting over.
4. **Vsync.** The same market at 120 Hz with the corrected timer: about 5.8 ms reported at 2/3 with TAAU (5.5 ms with `OPENGOTHIC_ASYNC_COMPUTE=0`). With the 7.5 ms target the scale stays between 2/3 and 3/4 after a try at 5/6, which takes 8.0–8.1 ms (two runs with TAAU on 2026-12-22). With DLSS the GPU takes about 7.1 ms at a fixed 2/3, too close to the target for a steady scale: it moved between 1/2 and 3/4 in one run (3 changes, the last to 1/2) and between 1/2 and 2/3 in the other (5 changes, the last to 7/12), at 6.0–6.7 ms P50 by view. Then the same at 60 Hz.
