# Windows in the crown spruce at medium distance: diagnosis

Date: 2026-11-25. Reason: the user frame is a spruce with rectangular lumens on the left in the middle crown, the right edge is dense. The frame is identified as the left spruce of the A1 (`fir-bough-shadow.mp4`, t≈12 s spruce-high ~950 px with 1080p, the camera azimuth ≈ 0° model-axis). Offline research: no run of the game.

## How it works now

Diagnosis as a system is not: this is a note about the defect of the species and proven levers. Full model of spruce A (grain 7, 7 175 cards, etc. 45 167 triangles on) the side of +Y carries vertical channels between the windings: in the gagging between the hands there is no coating on any mipe. From azimuths, where this side looks to the left edge of the frame (0° and mirrored 180°), the channels read like rectangular windows. Mips at this height (card ≈3 px, needle less than a pixel) turn natural ripples into solid flatbreads and clean gasses, but the background area almost does not change.

In the main aisle of the game and the test bench at spruce, a stochastic threshold retaining the coating is already working (`BK_HASHED_ALPHA` in the explicit glTF MASK, `drawbuckets.cpp:528`, `main.frag:alphaThreshold`): Texel with 0,3 alpha remains in 30 % of frames, TAA history averages edge to coverage.  0,5 threshold binarizes only shadows and frames without TAA. Therefore, "include soft coating" - blank editing.

## Figures

Full model offline raster (`tree_hierarchy_raster.py`, drivers and data – `~/.local/share/gothic-ai/tree-crown-windows/offline/`): azimuth 0°, slope 0°, middle crown (30–70 % of the height of the contour), background inside the circuit, half in the center of the contour.

| Mode | 950 px, left-back, % | 633 px, left/right, % | Share of background in windows ≥150 px on the left, % | Main window on the left, px² |
|---|---|---|---|---|
| mip 0 | 18,26 / 13,34 | — | 46,61 | 1 893 |
| meeps, 0,5 (threshold shades, no shadows TAA) | 17,93 / 12,55 | — | 53,43 | 1 903 |
| maintaining coverage (play type) | 18,05 / 12,77 | 17,67 / 13,03 | 42,19 | 1 754 |

 180° azimuth – Precision mirror (right window): asymmetry sewn into the model, not into the camera.  1400 px and +1 LOD bias control do not change the picture. Mips selected strongly (LOD crowns p50 5,02 at 950 px), zero threshold effect "- not mips used".

## Proven levers and why they did not pass

| Lever | Result | Verdict |
|---|---|---|
| Keeping the coating instead of 0,5 in the main aisle | already in the engine; softens only the edges of windows (−11,2 p.p. the proportion of large windows against the windows 0,5) | single |
| Mik-LOD −1 / −2 | the proportion of large 43,0 / 43,3 windows is worse than the base 42,19 %;  −2 is still 8–12 Texels per pixel | it doesn’t help, then there’s the noise |
| Thresholds 0,35 / 0,25 | von −3,7 / −5,4 p.p against mip 0 (outside ±1 p.p.), windows more "rectangularher" (54,0 / 57,2 %) | wrong passageway |
| Rare side geometry | there are windows at any meep and threshold | defect |

The tone of the levers is within ±2 %, but there is no gain in the nature of the windows. Keeping the coverage against 0,5 mode gives +12,6 % of tone – this is the difference between the main pass and the shadow, not the lever drift.

## Decision and continuation

 2026-11-25 user: Repair the generator (`fir_tree.py`) by reorienting and placing existing **without triangles and cards** rare-side cards - feed growth would hit the 8 ms budget (~0,78 ns per needle triangle inside the forest). Executor: branch `codex/tree-crown-windows`, offline acceptance old | new (asymmetry ≤2 pp., large windows are not higher than the previous, tone ≤2 %, IoU silhouette ≥0,97, counters match), then reassembly of the chain and one window application ≤4 min to the route clip A1. Stop rule: without growth of tris criteria are not achieved – stop and number to the user.

During the A1 review, the presenter checked the silhouette of the shadow on the ground, not the crown cover, and this area was missed; route-plate A1 pass 905→225→905 px, whereas the ×4 set received the heights 519 px. The zone of large seals and a full model at medium distances did not take the eyes.

## Artifacts

- Sheets and tables: `~/.local/share/gothic-ai/tree-crown-windows/offline/sheets/` (`az000-950.jpg`, `az000-950-coverage.jpg`, `zoom-az000-950-levers.jpg`, `contact-950.jpg`), `metrics.json`, `metrics-coverage.json`, drivers `driver.py`, `coverage.py`, `analyze.py`, `sensitivity.py`.
- Frame source: `~/.local/share/gothic-ai/tree-crown-windows/a1-t12.png`, crop `t12-left-tree.png`.
-  git: `shots/tree-crown-windows-az0.jpg` sheets and `shots/tree-crown-windows-levers.jpg`.
- Continuation describes the editing of the generator and reception. [PR #1811](https://github.com/kaifaty/GothicAI/pull/1811) · [Plan 8 ms](tree-8ms.md).
