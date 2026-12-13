# Half- SSAO strips with step 5 px (31.10.2026)

## What you saw

On the harbour remaster footage (M5, Ryzen, Vulkan, NVIDIA, 1280×720) vertical walls in the shade
stripes: One in five columns is darker. Phase one in all frames and channels, vertically nothing.
Strongest on texture in the shadow where SSAO extinguishes scattered light. The reason is SSAO in half
resolution (`fba25927b`, `[INTERNAL] halfResAoFog=1` by default with the 29.10).

## Mechanism

`ssao.comp` texel AO number x was placed in NDC `(2x+1)/(W/2) − 1`. It's definitely the boundary between pixels
depth of 2x and 2x+1. At the nearest depth sample, the pixel selects a rounding error. Primary W = 1280
 640 = 5·128 divisor and the error depends on the `x mod 5`. The choice of left or right pixel is repeated
 5 of AO texels, i.e. 10 of the screen pixels. Its harmonics give peaks on 10, 5 and 3,3 px; by
vertical same story with 360 = 8·45 gives peak 7,5 px. Model for CPU — [`rounding.py`](rounding.py).
The GPU division is not rounded like IEEE, so the strongest harmonic was 5 px
the structure is the same: with 1024 (divisor 512), the choice does not change, with 1920 and 3456, the period is different.

The second trouble of the same place: the tracing point is on the border, and the depth is taken from the neighboring one
pixel, half pixels to the side. On the sloping surface, the point goes under it, and SSAO
self-shadow. So half SSAO darkened the frame in 3–4 times stronger than the full.

## Change

- `ssao.comp`:  AO traces from the top left pixel of the depth of its 2×2 block, that is, from the top left pixel
  center of the pixel, not the boundary.
- `ssao_blur.comp`: bilinear half- AO sample takes into account this half-pixel shift.
- `fog.frag`: a mist mask in half resolution read the depth at the same boundary;
  now `texelFetch` of the same pixel. His readers divided the dimensions as whole, so when odd
  the width of the window, the right half of the screen lost the shadow of fog; now the ratio is rounded upwards.
- With `halfResAoFog=0`, the formulas are the same as they were: full resolution frames matched to bit (`banners-b`)
  or within 0,000 of 255.

## Measurement

The scene-- `harbour-motion-stripes.bench` from PR #612 (two types, noon, set `harbour-motion-2`),
Ryzen, 1280×720.  [`stripes.py`](stripes.py): horizontal high-pass lines are averaged
the peak FFT at 5 px is divided by the median of the spectrum. Darkness SSAO - average
the frame difference module without SSAO (`zCloudShadowScale=0`), from 255.

| Variant | Peak 5 px: quay-west / banners / banners-b | Darkness SSAO: quay-west / banners |
|---|---|---|
| It was: halfway (`main`) | 23,1 / 62,1 / 63,1 | 1,06 / 2,05 |
| **Steel: half-hearted** | **3,0 / 3,3 / 3,1** | **0,26 / 0,40** |
| Complete (`halfResAoFog=0`) | 3,1 / 3,5 / 3,3 | 0,24 / 0,39 |
| SSAO switched off | 3,1 / 3,5 / 3,3 | 0 |

Half vs. full after editing: average brightness −0,01 from 255 (was −0,8 and −1,7); after
 17 px window remains 0,03 - sample noise, not pattern. Peak 8 px vertically
the same with and without SSAO (4,4–4,9), that is, the seams at the junctions of the 8×8 groups are not visible on the frame.

From left to right: it was, became, full resolution, without SSAO (crops 200×120, ×3).

![banners](banners.jpg)

![quay-west](quay-west.jpg)

## The price of the frame

Mac (Metal, 100 %, before and after alternately), GPU mean before → after: 20,4 / 18,8 → 18,1 ms,
 20,0 → 20,0 interior 21,0 → 20,6. Ryzen  CPU, FPS before and after the same
neighbourhood. Details - [`docs/performance.md`](../../../docs/performance.md#plan-and-log) magazine, entry 31.10.

## Mac

The default engine only includes SSAO on a discrete graphics card, while Metal on a Apple GPU responds
"integrated" (memory).  Mac SSAO works if `Gothic.ini` is specified `zCloudShadowScale=1`
(so-called). There are the same bands with a different period depending on the width: with 3456 model
grant ~27 px.

## Halo of horizontal passage of blur

`ssao_blur.comp` blurs AO separately, by groups of 8×8 pixels, through an array `shared`
`samples[15][15]` (locality −3…11). The vertical passage reads the 3 lines above and
below the group, so horizontal should blur 14 lines: −3…10. He was blurring lines 0…14:

- the −3…−1 halo lines were not blurred;
- the second circle (8…14 lines) took the center and its depth from the line on 8 above;
-  12…14 were read and written behind the array, that is, in the −3…−1 lines of the neighboring right
  column: the columns of the 1–7 group upper halo was wiped;
- the result was written in place while the neighbors were still reading the same line.

Now the stream blurs `y−3` and `y+5` strings (the second, if it is no further than 10), holds both results in the line
registers, then `barrier()` and record. Frame boundary check out of blur gone: halo lines behind edge —
copies of the extreme line (clamp), their blurring is the blur of the extreme, and the pixels behind the edge are still
noteless.
 CPU — [`blur_model.py`](blur_model.py): each 14 string is written once, per array
nothing comes out, the result coincides with the usual separate blur to bit.

Measurement – the same harbour frames (Ryzen, 1280×720), the average difference module from 255, according to the group lines —
[`tile_rows.py`](tile_rows.py):

| Pair | quay-west | banners | banners-b |
|---|---|---|---|
| Two runs of one assembly | 0 | 0 | 0 |
| It was a slap, half a slap | 0,005 | 0,010 | 0,010 |
| It was a full-on, full-on (`halfResAoFog=0`) | 0,005 | 0,010 | 0,010 |
| Darkness SSAO (with SSAO vs. without) | 0,27 | 0,40 | 0,40 |

Only the 0–2 and 5–7 lines of each group change;  3–4 Halo lines are not read and remain the same
(except for 1–3 pixels per frame next to the changed ones - they are affected by the smoothing). In the 0 column of the group
the top lines moved three times less: records for the array did not fall into it. More 1 from 255
 0,03–0,16 % of pixels changed, 8–9 maximum from 255 at the edges in depth. Peak 8 px vertically:
it was 4,5–4,8, it was 4,6–4,9, without SSAO 4,4–4,6;  SSAO darkness has not changed (half of the total 0,266 / 0,402,
full-fledged 0,244 / 0,391). The eye was not visible before; the book is a read-out of the book and
wrong lines, not a noticeable defect.

From left to right: there was, therefore, a difference ×30 (crop 120×80, ×3): the bands of difference go at the seams of the groups.

![blur halo](blur-halo.png)

The price of the frame is Mac (Metal, 100 %, 3456×1918, SSAO from `zCloudShadowScale=1` to `Gothic.ini` games,)before and after
alternately, one place at launch, with load average 7–14:

| Place | GPU mean, MS | became | FPS: was became |
|---|---|---|---|
| Market | 17,47 / 17,61 | 17,58 / 17,61 | 62,4 / 61,8 → 62,0 / 61,9 |
| Forest | 21,96 / 19,83 | 19,81 / 19,79 | 48,8 / 54,0 → 54,1 / 54,2 |
| Interior | 20,69 / 20,70 | 20,58 / 20,71 | 44,4 / 44,6 → 44,8 / 44,6 |

First run of forest to edit - ejection (p95 26 ms vs 21). A couple more markets and forests were under load
(load average 40–90) and it went ±1,5 ms both ways. Prices unchanged: horizontal passage
 14 instead of 15, one line is added `barrier()`.

## Not in

- The `fogEpipolarOcclusion` path ( `-vsm 1` only) with `fba25927b` writes to a half map on the
  full frame coordinates: the left upper quarter of the screen is stretched over the entire frame.
  By default, VSM is off; corrected 31.10 ([report](../2026-10-31-vsm-fog-lut/README.md)).
