# Port promenade

The `quay-4` set (user, 2026-10-24: yes "is"accepted)and enabled, and the working content on the Mac — `working-6`.

Asset [pipeline](../../../../docs/remaster-pipeline.md) and the first pilot of the regime **Texture Only** (2026-10-24). The shape of the original texture is correct, only the craft improves: each of the seven textures is an edit of the original in `image_gen`, processed by the artist [`edit_texture.py`](../../../../scripts/content/edit_texture.py). Entrance for generator and brief prepares [`texture_only.py`](../../../../scripts/content/texture_only.py). In this file:
- [plan-sheet](intent.md), decision-making `decisions.md`;
-  `build.json` assembly specification, manifest `asset.json`;
- reviewer's verdicts in `reviews/`.

![Original and quay-4: the edge of the embankment, pier, staircase, transition to the ground; near-right](quay-4-vs-original.jpg)

## How's it going

| Step | What | Time |
|---|---|---|
| Original and measurement | `original_view.py` seven-texture;  UV period, area and what is drawn - from the city table | minute |
| Entrances and briefs | `texture_only.py prepare`: squares as is, stripes (8:1 curb, 4:1 bar) are sliced and folded into the generator canvas | seconds |
| Editing | 14  `image_gen` calls in parallel, two variants; lay-out | ≈ 10 minute |
| Selection | on the sheet and crops: the 1 transition option added the plate to the ground, the 2 variant was taken from all | minute |
| Processing and assembly | `texture_only.py assemble`, `edit_texture.py`, `building_set.py build` | minute |
| Shooting | Mac,  [`harbour-quay.bench`](../../../../scripts/content/harbour-quay.bench) scenario from cameras `city-intent.bench` | 2 set-up |
| Reviewer R3 | 5 angles × 2 of order, then 2 × 2 on the corrected set | ≈ 2 minutes to the verdict |

## Sets

| Set | What's changed | Outcome |
|---|---|---|
| `quay-1` | seven edits, relief as in `market-15` | RR3All five angles are passed or disputed only in the original. We have the best results in all ten verdicts. Our flaws: scaly ripples of the normals map in the shade, red border in the dark seams of the wall, cellular pattern on the grass of the transition |
| `quay-2` | relief from the shape ≈ 2,5 cm, its smallest strip is smoothed out on 1 cm; dark-pixel stain-spot | the ripples are gone, the edge is almost the same |
| `quay-3` | the color is not less than half the pixel of the original | red pixels on the wall in the frame 3,8% vs. 2,9% in the original and 8,4% in the `quay-1`. RR3 curb: failure in one order - wavy strokes on retaining wall `MAUER` |
| `quay-4` | new `MAUER_01` editing: the brief prohibits the drawn pattern (wavy and worm-like strokes, hatching, honeycombs) and asks for flat chipped faces; of the three edits, the third | RR3 the edge of the promenade PASS / PASSNoticeable flaws only in the original (texel ladder on the curb, blurred wall) |

The red border was not from editing: the original 512 px stretched in 2048 along Lanzos, and the shade was taken almost pixelally and drew a colored filter ringing around each seam.

## Reviewer

| Racource | `quay-1` | `quay-3` | What decided |
|---|---|---|---|
| Pier | PASS / REJECT — controversially | — | Refusal of the original: moss is less than he has, the 3 point is symmetrical |
| The edge of the promenade | PASS / PASS | REJECT / PASS — controversially; `quay-4` PASS / PASS | `quay-3`: wavy strokes on `MAUER` - a pattern of the generator editing itself; new editing doesn't paint it |
| Transition to the ground | PASS / PASS | PASS / REJECT — controversially | Refusal by original: soapy, moss less |
| The stairs | PASS / PASS | — | Steps sharper, tone within 1% |
| Iron-burse | PASS / PASS | — | The fiber is clearer, the original has soap |

Details in the frame (standard deviation of fine brightness) we have on 4–21% more, the average color of textures in 1–5 units sRGB from the original, the share of moss is the same.

## What's out

- **Mode's working.** Seven textures from the original to the tested set – in one go, without drawing layout. Reviewer blindly calls the material our best in every verdict.
- **The supplement is modest.** In the game at these distances, the difference is seen mainly close to the. Most of all - the curb, steps and bars, which have the original soapy.
- **The generator draws its pattern.** Grass with worms, butt with wavy strokes. The treatment removes it from the relief, but not from the light. Helped Brief: direct ban of the drawn pattern "and flat chipped faces" (`quay-4`); now he's in the template `texture_only.py`.
- **Symmetrical paragraph "moss equally?"** twice refused the original. The item should be directed as written down by [cabin](../harbour-hut/README.md).

## Second generator: Qwen-Image-Edit-2511

Supplied to Ryzen (ComfyUI with ComfyUI-GGUF in `~/gothic-ai/qwen-edit/`, weight on NAS `/mnt/shared/gothic-ai/qwen-edit/models/`): model Q4_K_S from unslothcoder Qwen2.5-VL-7B Q4_K_M with mmprojlicense Apache 2.0. Graph – ComfyUI `image_qwen_image_edit_2511` template without Lightning: 40 steps, cfg 4. Start – one `gq batch` application script, next to each picture a recipe with SHA-256 models.  RTX 3080 — 9,3 with a step, about 8 minutes per picture: 4 GB models do not fit in video memory.

The first sample is the retaining wall `MAUER_01`, the same pump, two grains. The layout holds, but the stone is drawn like dried clay with strokes, and on the second option a small grid appears:

| Change | Little detail, 1 px | 1–3 px | Saturation | Peak of the net 8/16 px |
|---|---|---|---|---|
| original (stretched ×2) | 8,2 | 12,8 | 28,1 | ×1,3 |
| gpt-image | 17,4 | 15,4 | 35,0 | ×2,7 |
| Qwen, grain 1 | 9,2 | 12,5 | 27,6 | ×2,7 |
| Qwen, grain 2 | 6,6 | 11,5 | 25,3 | ×3,7 |

 Qwen doesn't add details - the same "soap" the study says (VAE). gpt-image it gives twice as much detail, but with its own pattern.

User (2026-10-24): "Scoring on qwen, it does not suit us". The second edit generator is not used, the other six textures did not go through it. Installation, weights and script removed (according to the user's word; the script is in the history of git, commit `e05b534ff`).

## Not done

-  `HAFENRANDSTEIN_01` and `HARBOUR_WOOD_IRON_01` bands are packed with 2048: `pack_materials.py` and DDS recording can only be squared.
- Reviewers R1 pp2The concept in this mode is the original itself.
