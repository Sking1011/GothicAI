# Materials quality pilot, iteration 2

20 october 2026. The same **seven-piece**, scale **1** are obtained in all. Visual detail count passes the tolerance of ±20% in **7/7**, the middle color is **7/7**, the maximum error of the average linear RGB **0,00009043** at the threshold 0,005. Eight built-in image_gen calls per **310,527 with**, maximum two attempts per material. The second challenge was needed only by the steps: the first picture contained five full steps and a cropped sixth, the second - six steps.

Four materials marked with detector after color correction; they are only processed by Marigold, mixed by 50/50 in linear RGB and re-painted in color. After that, the flag remains with **4/7**. Semi-strong processing weakens the stripes and preserves the steps, but the complete elimination of light does not confirm the.

## Number of details and colour

The score below is made from our new pictures and checked on the final sheet B/2. Original textures, their previews and game panels of the original in this iteration were not visually opened and the generator was not transmitted. The host gave the original score with text. Spectrum – reference: `1/period_uv`, not a criterion for regeneration. U right, V down; the number of stones approximate, including parts on the boundaries of the tiles.

Full values, directions, spectrum confidence, SHA and all detector fields: [material-metrics.csv](material-metrics.csv). Accurate Prompts and History of Attempts: [pilot-register](../../../data/content/quality-pilot-2.jsonl).

| Materials | Setted U × V | It's counted in our picture | Spectrum U × V | Color error RGB | Flag before the | Marigold |
|---|---|---|---|---:|---|---|
| ROOF_01 | ≈14 × 10 | 13–14 scoring in row, 10 rows | — × 10 | 0,00001536 | yes | 50% |
| PFLASTERSTEIN_01 | ≈16 × 16 | ≈15 × 15 stone-stone | 12 × 15 | 0,00007043 | no No | no |
| BODENDIELEN_01 | 1 whole-length × 5 | 5 full width board, 4 seam | — × 5 | 0,00001119 | no No | no |
| ROOF_INSIDE_01 | 3 module × ≈20 board | 3 support/module, 19 rows between the bandages | 3 × 10 | 0,00009043 | yes | 50% |
| WALL_03 | 1 module; 2 struts, 2 straps, 2 lower struts | all parts are saved, there are no additional slanting | — × — | 0,00003695 | yes | 50% |
| HARBOUR_STAIRS_01 | 2–3 × 6 steps | 6 step, by 2–3 long-slab | 14 × 11 | 0,00001488 | yes | 50% |
| HAFENKAI_BODEN_01 | ≈5 × 6 | ≈5 × 6 polygonal | — × — | 0,00002562 | no No | no |

Maximum deviation of the leading quantity - 6,25% by paving (15 instead 16), at the interior roof 5% (19 instead 20). The grain and seams were not considered separate parts. The spectrum of the internal roof gives 10 rows instead of visible 19At the steps 11 instead 6; you can’t change scale at these peaks.

U WALL_03 the slacks reach the bottom of the slack approximately in 25%/75% width instead of the given 30%/70%; ends on the racks about 34% height from the bottom instead of 40%. relative deviations of the position around 17% and 15%; both of the slacks remain in the lower corners. Plaster light gray-green, dirtier at the upper bandage and frame.

## Centimeters in the prompts

For repeatable surfaces, separate, weighted medians `uv_axis_span_cm / (uv_max − uv_min)` from the stored numerical value are taken `texture-intent/final-measurements.json`. At the boards and the embankment on 30 tiled-sections, at the paving 29. The roof took 12 atlas-sections, attributed by the final census to the repeatable surface (share 0,73447); maps and pixels are not needed for this. For three architectural modules, the U/V dimensions are saved from the `city_set.PHYSICAL_METRES`.

It's a geometry sizing, not a length of every detail in every place in the world. Centimeters are calculated separately for each axis: **100 × meters per UV unit/set number**. In the prompts themselves, the number, centimeters, direction and scale 1.

| Materials | Meters/ UV by U × V | Part size in the prompt, see |
|---|---|---|
| ROOF_01 | 13,4354 × 6,7872 | ≈14 penny-wise 96,0 U; 10 row 67,9 V |
| PFLASTERSTEIN_01 | 6,0000 × 6,0000 | ≈16 × 16 stone 37,5 × 37,5 |
| BODENDIELEN_01 | 6,5937 × 3,1061 | length 659,4 U, 5 boards by 62,1 V |
| ROOF_INSIDE_01 | 14,48 × 6,42 | 3  482,7 U, ≈20 series 32,1 V |
| WALL_03 | 2,00 × 2,06 | module 200 × 206; the points of sloping 60 from the edge and 82,4 above the bottom |
| HARBOUR_STAIRS_01 | 3,40 × 2,56 | 2–3 slabs of length 113–170 U, 6 rows 42,7 V |
| HAFENKAI_BODEN_01 | 8,0012 × 7,9973 | ≈5 plate according to 160 U, ≈6 over 133,3 V |

ROOF_INSIDE going back `roof_canvas`: three square modules 681² with overlapping canvas **1536×681**, origins 0/428/855,centres of supports 256/768/1280. Stretching of the source in the composition 1,0; after assembly, one resemple in UV storage 1024². Stands, horizontal boards and tying are retained.

## Detector and half-strong IID

Order: image_gen → allowed joints → middle color correction → detector → **flag-only** IID → `(linear(input) + linear(IID))/2` → sRGB → color correction → detector. Three materials without a flag prepared PNG-albedo saved byte. Normal/ORM all of them have a previous CPU filter.

E — maximum one-way; LF — p90−p10 blurred log brightness; P — plane-scale. Here are the before/after, the full forces of both axes are in CSV.

| Materials | E | LF | P |
|---|---|---|---|
| ROOF_01 | 0,5515 → 0,2877 | 0,0642 → 0,0618 | 0,0462 → 0,0158 |
| PFLASTERSTEIN_01 | 0,0121 → 0,0121 | 0,0275 → 0,0275 | 0,0215 → 0,0215 |
| BODENDIELEN_01 | 0,0425 → 0,0425 | 0,0595 → 0,0595 | 0,0230 → 0,0230 |
| ROOF_INSIDE_01 | 0,1018 → 0,0787 | 0,0877 → 0,0316 | 0,0707 → 0,0138 |
| WALL_03 | 0,3175 → 0,0331 | 1,3106 → 1,1703 | 0,1042 → 0,0849 |
| HARBOUR_STAIRS_01 | 0,1839 → 0,1478 | 0,1919 → 0,1437 | 0,0351 → 0,0307 |
| HAFENKAI_BODEN_01 | 0,0619 → 0,0619 | 0,0452 → 0,0452 | 0,0170 → 0,0170 |

The flag remains at the roofs and steps due to the stripes, against the wall - primarily due to the drop in light plaster and dark frame. The detector does not distinguish between pigment and lighting. Six steps, light erased edges and dark stepping stones have survived; like the shingle, they are read after the mixture. More IID no flag-dropping.

Marigold launched on dev-ubuntu: `prs-eth/marigold-iid-lighting-v1-1`, revision `08c3930bb641abf786ba44ce92547507ebefbc16`, fp16, DDIM, 4 step, ensemble 1, resolution 768, match input resolution, seed 20261020.  **3,461 with** download, four **4,850 with** pictures, peak allocated **3863,5 MiB**, reserved **5010,0 MiB**. Before launch freely **5144 MiB**; it was only `gothic-gemma` that was stopped **12525 MiB**. Stopping **12:20:49–12:21:01 UTC (12 s)**; trap immediately launched the service. After heating up all four active, Gemma HTTP 200, free 5144 MiB. Launch waited for release of someone else's GPU-block; decider and other services did not stop with this run.

## Game comparisons and sheets

All four **removed** variants are one new build of this worktree via gq to Ryzen: original / unchanged city-3 / iteration of 1 B / iteration 2. Cameras, save, noon and settings are the same. Four exit 0 games, seven frames each, script completed. Original Discovered 7/7 Target Textures with 0 Replacements; each of the three sets applied 7/7 substitutions to 58 materials and 0 to target originals.

| Point | Materials | One picture per dot |
|---|---|---|
| Roof | ROOF_01 | [roof.jpg](roof.jpg) |
| Upper quarter | PFLASTERSTEIN_01 | [upper.jpg](upper.jpg) |
| Ceiling house | BODENDIELEN_01 | [house.jpg](house.jpg) |
| Interior | ROOF_INSIDE_01 | [interior.jpg](interior.jpg) |
| facade | WALL_03 | [facade.jpg](facade.jpg) |
| Promenade | HAFENKAI_BODEN_01 | [quay.jpg](quay.jpg) |
| Steps | HARBOUR_STAIRS_01 | [stairs.jpg](stairs.jpg) |

[Sheet of Seven Materials: B /Iteration 2](materials-b-v2.jpg), [same-submitted 2×2](materials-b-v2-repeat-2x2.jpg). Only our albedoes are on the sheets. In comparison with B, the roof again consists of individual shingles, paving - from small stones, the ceiling has five readable one-piece boards, the wall has two lower scaffolds. The re-enactment of the slabs remains noticeable; scale task-fixed. On a separate new game frame of the steps their edges and dark steps are read.

SHA256 binary: `eade3ea4e5cf4905004c52220663f71503a2732d8483de31ba39d7d7ac8eb968`. The starting scenario is unchanged [quality-pilot.bench](../../../scripts/content/quality-pilot.bench); SHA binary, script and save tested after all four launches. 28 raw frames and logs lie outside git in `~/.local/share/gothic-ai/content-staging/pilot-2-captures/`.

## Set, source and repetition

Staging `~/.local/share/gothic-ai/content-staging/pilot-2/`: **58 materials, exactly seven substitutions**. Others **51 record 153 DDS coincidentally city-3**. The engine, the work content, the rest of the materials and the template of the Bible did not change; sub-pattern.

The Invariable Origins of Eight Challenges image_gen (including both steps), their exact prompts and four results IID - `~/.local/share/gothic-ai/content-sources/quality-pilot-2/`. Backup in `~/gothic-ai/content-backup/sources/quality-pilot-2/` on dev-ubuntu is verified by SHA: **12/12 PNG**. Model/version and seed of the built-in image_gen tool are not disclosed; the scalings and the original bytes are saved.  `content-staging/quality-pilot-2-sources/` cards prepared by PNG and JSONL IID — `~/.local/share/gothic-ai/quality-pilot-2/`.

```bash
run="$HOME/.local/share/gothic-ai/quality-pilot-2"
uv run --no-project --with numpy --with pillow --with scipy python scripts/content/quality_pilot_2.py prepare
#  dev-ubuntu: marigold_iid.py gets a boost prepared/flagged/*.png.
#  stdout JSONL and outputs are returned to marigold.jsonl and marigold-output.
#  visual-counts.json – a manual count of our pictures (also saved in the registry).
uv run --no-project --with numpy --with pillow --with scipy python scripts/content/quality_pilot_2.py build --visual-counts "$run/visual-counts.json" --marigold-dir "$run/marigold-output" --marigold-log "$run/marigold.jsonl"
# Repeated build requires fresh --staging-parent: existing set is not erased.
QUALITY_PILOT_TASK=gothic-ai/quality-pilot-2 scripts/content/capture-quality-pilot.sh --prepare
# --capture alternately original, city-3, pilot-b, pilot-2 in one directory.
scripts/content/capture-quality-pilot.sh --compose-2 "$HOME/.local/share/gothic-ai/content-staging/pilot-2-captures" reports/content/2026-10-quality-pilot-2
```

Checks: **539 passed  13,74 with** (`pytest scripts/content/`, Ryzen, gq quick); `map_textures.py check` — **71 line**; `registry.py check data/content/quality-pilot-2.jsonl --content-root … --source-root …` — **7 recipe / 12 PNG**, maps checked; backup **12/12**; four capture tests — **28 staff**, exit 0. Build the engine for shooting, `bash -n` and `git diff --check` passed. The common server and protocol are not affected by this task.
