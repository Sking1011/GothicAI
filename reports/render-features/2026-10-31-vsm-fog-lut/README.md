# Mask of fog with `-vsm 1` in half resolution (31.10.2026)

## Previous state

With `fba25927b` (`[INTERNAL] halfResAoFog=1` default with 29.10) fog shading map
`sky.occlusionLut` half the frame on each axis. The main path (`fog.frag`, computational version)
that's taken into account, after PR #620 - from the top left pixel of the depth of its block. Path VSM
(`-vsm 1`, it was turned off by default,) and remained the same: `Renderer::prepareFog` started
`fogEpipolarOcclusion` the size of the depth buffer, and `fog_epipolar_occlusion.comp` wrote the mask on the
full frame pixel coordinates. The card was placed on the upper left quarter of the screen, and `fog.frag`
stretched it all over the frame.  3/4 streams were written outside the picture.

## Change

- `renderer.cpp`: `fogEpipolarOcclusion` launch sized `occlusionLut`.
- `fog_epipolar_occlusion.comp`: the card texel traces from the pixel depth `texel·ratio`, where
  `ratio = ceil(размер глубины / размер карты)`, computationally `fog.frag`. Slice
  the epipolar grid is taken by the same pixel, the recording is based on the coordinate of the map.
-  `halfResAoFog=0` `ratio = 1`, and the formulas are the same as.

## Verification

Scene - [`vsm-fog.bench`](vsm-fog.bench): harbor in 17:00 from eight directions and market in 9:00 from
four-four. It was run as a `shot` booth `scripts/perf.sh` in its copy on the Ryzen (Vulkan,
NVIDIA, 1280×720, `gq quick`, the window was shared with other people's games).  `main` (`60a447e6a`) and editing binary were compared with `-vsm 1`, when
`halfResAoFog` 1 and 0. Metric - [`compare.py`](compare.py): medium brightness difference module with frame
edits in full resolution (from 255), raw and after blurring the 17 px (window quarters of the frame).
The blur leaves large shapes of fog shadows and removes leaves, water and "passers-by"
it executes the same code as the "after, full" code, so its numbers are the noise of two runs.

| Type | Blurred Difference: Up to, Half | afterward, halfway | before, full (noise) |
|---|---|---|---|
| h315 | 0,58 (upper-quarter 1,94) | 0,06 | 0,02 |
| m000 | 0,34 | 0,08 | 0,05 |
| m090 | 0,15 | 0,06 | 0,06 |
| m180 | 0,36 | 0,09 | 0,07 |
| m270 | 0,36 | 0,08 | 0,06 |

On these five quiet views, the old path differs from the full resolution by 2–30 times the noise.
After editing it's 0,06–0,09, close to noise; leftover. Raw difference after editing just above noise (0,22–0,35 vs
0,03–0,23): the silhouettes are affected, the half mask is coarser.  h000 and h270 are the old ways
further from full (0,41 and 0,23 vs. 0,17 after editing, noise 0,09).  h045–h225 looks at the walls
with hanging cloth and foliage: the noise of two runs there 0,07–0,19 (quarter frame to 0,43), and the metric
variants. Full table - conclusion `compare.py`.

Above – frames (before, after, full resolution), below – blurred difference with full resolution ×40.
The old path lays the shadow of the tower and roofs on the sky and stretches the shadow of the crown. After editing
only the edges of the silhouettes remain.

![h315](h315.jpg)

![m180](m180.jpg)

Odd window 1279×719 (640×360 card) after editing: blurred difference with frame 1280×720,
converted to the same grid, at the right and bottom edges of 0,14–0,33, throughout the frame 0,18–0,26.
The edges don't lose the shadow of fog.

The path without `-vsm 1` (shadow map) edits do not touch.

## Notes

- The first half-resolution run of the old binary forest scene in the morning, (which is then followed by a half-resolution run
  replaced: the camera was in the bushes) hovered after the first frame. Game time was up on 17,7 s,
  he stopped him through 300 from the test bench. The same binary replay on the harbor stage has passed. Old code
  I wrote outside the picture, but the connection with the hanging is not proven.
- The price of the frame was not measured: VSM is the way for experiments, on Ryzen the frame rests on the CPU. Halfway
  the passage now counts four times less than the Texels.
