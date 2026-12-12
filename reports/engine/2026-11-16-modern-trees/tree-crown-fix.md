# The lights on the side of +Y spruce A

## How it works now

In the generator of spruce A with grain 7, existing hanging shoots overlap the neighboring windings on the side +Y. The generator increases the indentation down from the mounting point maximum by 80 %. The effect smoothly goes to the base of the branch, skirt, top and lateral sectors. The generator then calculates the normals and the openness in the usual way.

 `fill_sparse_side` deliberately limits editing to `fir-a` with `seed == 7`, including when explicitly choosing grain 7. GLB the remaining grains of the set, 21, 33, 48 and 59, are reproduced by by byte.

The full 7 175 card and 45 167 triangle model including 38 745 of the needle triangles and 6 422 of the bark triangle.  GLB confirmed the same materials, UV and vertices of each triangle.  47 triangles generator has deployed the order of bypass after recalculation of normals. Tops of 1 027 cards on 54 branches moved. Maximum shift in Z — 0,73 m. Wood, XY projection and fastening points matched.

## Plan and log

### Where did the window come from

[Diagnosis of lumens](tree-crown-windows.md) connects the window with the full crown and placement of cards. At 0°, the main window lies on Y 2,05–3,19 m and Z 5,40–6,53 m. In this rectangle, centers are projected 19 of the cards, in the mirror sector -Y — 45and directly below and above on the + sideY — 32 and 33. Across the crown, the +Y (67,5–112,5°) sector contains the 34 branch and 979 cards. In the sector −Y (247,5–292,5°) 18 branches and 516 cards.

The screws are numbered from zero. For each branch in the table, an azimuth, length and number of cards are given.

| A wool | Storage height, m | Branches at the edges of the channel and inside it |
|---|---:|---|
| W07 | 5,36 | 61° / 3,58 m/ 51 and 127° / 3,81 m / 53. No branch in the +Y sector |
| W08 | 5,88 | 62° / 3,11 m/ 47 and 135° / 3,09 m / 44. Short intertier branches on 76° / 1,95 m/ 34 and 91° / 2,13 m / 32 |
| W09 | 6,37 | Missed position near 93°. Nearest branches of the slouch on 39° / 3,18 m / 40 and 165° / 2,95 m/ 40 diverge 126°. Inter-tiered on 36° and 165° |
| W10 | 6,90 | 95° / 3,10  41 returns full branch in sector |

### Offline acceptance 2026-11-25

The complete GLB before and after was compared in an orthographic chamber with a common grid according to the old model and accepted DDS. Coverage - the expected result of alpha-compositing under TAA. The background is measured inside the middle crown contour at 30–70 % height. Large windows are considered by weighted area background 150 px² with 950 px from 67 px² with 633 px. Tone - average linear brightness with normalization for coating. IoU compares the contours with the filled internal lumens after closing the 0,4 m disk.

| Azimuth/height | The background left/right, %, was | Difference, p. | Share of background in large windows +Y, % | Main window +Y, px² | Change of tone | IoU |
|---|---|---:|---:|---:|---:|---:|
| 0° / 950 px | 18,05 / 12,77 → 13,62 / 12,72 | 5,28 → 0,90 | 42,19 → 41,04 | 1 754,2 → 1 007,0 | −0,40 % | 0,99588 |
| 0° / 633 px | 17,67 / 13,03 → 13,32 / 13,03 | 4,64 → 0,29 | 39,68 → 36,44 | 763,1 → 464,6 | −0,40 % | 0,99687 |
| 180° / 950 px | 13,16 / 17,75 → 13,13 / 13,41 | 4,59 → 0,28 | 44,03 → 39,20 | 1 770,1 → 718,4 | −0,37 % | 0,99665 |
| 180° / 633 px | 13,30 / 17,58 → 13,30 / 13,36 | 4,28 → 0,06 | 41,98 → 36,35 | 758,7 → 443,6 | −0,35 % | 0,99640 |

Admissions passed on all four types. On 180°, the physical side of +Y is on the right. The left side of the screen is also in the. Minimum angle of fork shoots - 20,3° at the lower boundary 20°. The `fir.py` test was completed without any comment.

Counters, JSON and paired sheets lie in `~/.local/share/gothic-ai/tree-crown-windows/crown-fix/final/`.  `-mid-plus-y.jpg` marks the enlarged side of +Y, `-windows.jpg` - background map inside the crown. Table of threads and sectors - in `census.json` next to `final/`.

Silhouette changes by 0,31–0,41 % of the area of the old and new contours. The average edge of +Y accounts for 95,87–97,84 % of all pixels that have changed. The middle tiers −Y and the upper 10 % crown matched the pixel to the pixel. The pixels with addition and decrement and the sheets with overlap lie in `silhouette-xor/`. The presenter took four offline lists and close-ups of the middle crown. Hanging shoots closed the channels, the overall silhouette and tone were preserved.

### Reassembly of the set

The first Ryzen `37e032515198` batch application reproduced the accepted offline GLB by byte and assembled L1–L4 by regular selection. For L2, the selection chose a spare limit of 24,9 % from the full model. Intermediate L2 takes 11 246 triangles  2 050 cards with previous 5 645 and QQ 1 051. These files are in the archive, outside the set.

The application was completed by printing an imposter with `ModuleNotFoundError: character_tool`.  Ryzen source copy does not include `character-tool/src`, which is where the DDS codec comes from. The partial archive is located in `/mnt/shared/gothic-ai/tree-crown-fix/print-20261125T170350Z/out/`, measurement of intermediate L2 and magazine `~/.local/share/gothic-ai/tree-crown-windows/crown-fix/pipeline/`. The first application was waiting for 40,8 with and took the 186,3 queue with archiving.

In the builder L2 for this spruce added options for weight tone when selecting cards. The selection now remains within the original target limit of 12,5 %, even if the comparison is lost. On Mac with the original atlas, he gave the 5 642 triangle and 1 040 cards. Full GLB coincided with the accepted. Material and UV of the original needles reused.

| Level/elevation | The cards, it was a | Triangles, it was | Max. Deflection of the lumen, p. | Change of tone, % |
|---|---:|---:|---:|---:|
| L0 | 7 175 → 7 175 | 45 167 → 45 167 | — | — |
| L1 / 400 px | 2 685 → 2 690 | 15 052 → 15 053 | 0,925 → 0,797 | −0,116 → −0,370 |
| L2 / 200 px | 1 051 → 1 040 | 5 645 → 5 642 | 1,048 → 0,392 | −0,653 → −0,309 |
| L3 / 100 px | 336 → 345 | 2 257 → 2 257 | 0,635 → 0,629 | +0,359 → +0,105 |
| L4 / 50 px | 199 → 205 | 1 406 → 1 406 | 0,934 → 0,923 | +0,472 → +0,311 |

The light and tone of each stage are measured by five types of comparison with the light of the L0. The deviation of the lumen decreased at all stages. Final deviations of lumen and tone within 1 pp and 0,5 %, triangles within the agreed limit +2 %. Tables are in `pipeline/level-readback/comparison-L1-L3-L4.json` and `l2-refit/accepted/L2-metrics.json` next to offline listings.

Before the agreed `2cc5033f23ae` restorative application for Ryzen, the source composition and both coding and reading chains were checked BC3. Imposter, strict hierarchy and ×4 ended successfully. The application was waiting for 0,25 with and took the 410,5 queue with archiving. Archive of the seal — `/mnt/shared/gothic-ai/tree-crown-fix/recovery-20261125T171331Z/out/`.

The new set lies in `~/.local/share/gothic-ai/remaster/trees-fir/crown-fix/`.  SHA-256 checked for all `content/` (337) and `forest-1024/` (366) files, manifests lie next to each other. The arrangement of 1 024 firs and the original DDS bark and needles coincided with the `bough-x4`.

In ×4, the same 7 175 source cards and 1 673 parent nodes. Baked parents contain 3 383 cards (was 3 370) and are served in long-range slices. In offline calculation with the same camera on full sections, one spruce feeds 38 745 of needle triangles in both versions. Calculation of the submitted triangles on the cameras lies in `pipeline/recovery/x4-counters.json` next to offline lists.

### Shadow route

The user's archived frame matched the original PNG at 12 s the. The archived route uses the same `fir-bough-shadow.bench` and 60 points of the original flight duration. The new recording repeated the script byte on the same executable file with the pilot turned on. Left instead of S122 corrected spruce ×4, middle and right are stored as archived.

Both recordings contain 2 082 frames  1 920 × 1 080 and 30 frames/s. On all 258 matching tics with three full L0 crowns, the counters matched. Both runs are served with 21 525 source cards and 116 235 needle triangles. At 12,000 with S122 and ×4  118 109 → 117 947 of the needle triangles. The difference includes choosing a left spruce slice. In the calculated comparison of long-range slices ×4 on the frame 1029 left spruce gives 35 106 → 35 468 triangles of needles (+1,03 %). Separate measurement of forest prices was not carried out according to the budget rule.

The presenter took three pairs of 360 frames and matching counters on 258 ticks. In the middle tier of the left spruce at the mark 12,000 with the clearances became smaller. On the six pairs along the route, including the turn and return, the overall silhouette, tone and shape of the shadow are visually preserved.

The clip is in `~/.local/share/gothic-ai/tree-crown-windows/crown-fix/window/window-20261125T172431Z/fir-bough-shadow.mp4`. In the adjacent folder `pairs/` are the received pairs `frame360-whole.jpg`, `frame360-left-crown.jpg`, `frame360-left-tree-shadow.jpg`, route sheet `route-shadow-sheet.jpg` and counter reconciliation `guard.json`. Clip, profile and journals are archived in `/mnt/shared/gothic-ai/tree-crown-fix/visual/window-20261125T172431Z/`. SHA-256 the video matched the local copy.

The only window application `170fd5b3c505` waited for 0,27 s. The game recorded a clip for 109,85 c, the slot with archive took 111,68 with the limit 4 min. Total queue employment was 596,8 with two batch applications and 111,68 with window applications.

### Code checks

`python3 scripts/check.py plan` I chose two test files. `python3 scripts/check.py run` gave 32 passed and one missed without a set. Missed test launched on the same final GLB and original atlas. He reproduced L0–L4 by by byte.
