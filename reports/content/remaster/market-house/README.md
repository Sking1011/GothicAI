# The market house

Asset [pipeline](../../../../docs/remaster-pipeline.md): half-timbered lower city and port edge, seven textures - stone base (`FACHWERKBASEMENT_EMPTY_01`, `_WINDOW_01`, `_CHAIN_01`) and upper floor (`WALL_03`, `WINDOW_03`, `WALL_04`, `WALL_05`). In this file:
- [plan-sheet](intent.md), [concept](concept.md), [decision-making](decisions.md);
-  `build.json` build specification, `asset.json` manifest (sources with SHA-256 and C2PA, selection, verdicts, gates);
- reviewer verdicts in `reviews/`, sheets of sets `market-<n>-*.jpg`.

Accepted and enabled set `market-15`: "Accepted" (2026-10-24). Working content on Mac — `working-5`.

![Original left, right market-15](market-15-vs-original.jpg)

## Sets

| Set | What's in it | Outcome |
|---|---|---|
| `market-1`…`market-8` | base and upper floor model in Blender (`basement_bake.py`, `fachwerk_bake.py`) by measurement of the original, whitewash procedural | User: boot "smoother and rectangular than the original", blocks near the ground "too regular", the wall is cleaner than the original ([default 9d, 9e](../../../../docs/remaster-defaults.md)) |
| `market-9` | but with wedges and lenses, rough-cut blocks of unequal height, embroidery in places; the plaster is dirty, like the original | The whitewash is still "artificial" next to the original |
| `market-10` | whitewash `image_gen`; slashes cut and cut in a level with racks and rigs | Repeat pattern seen |
| `market-11`, `market-12` | one whole picture of plaster for each square between the beams, dirty all over the area, dirt painted under the beams of this square | "More" soapy original |
| `market-13a`…`13c` |  CC0 Poly Haven (`painted_plaster_wall`, `worn_mossy_plasterwall`) scans on top of the image, frequency separation | Better 13cBut next to the original, it loses |
| `market-14` | all seven textures - edits of the original `image_gen` ([editing](../../../../docs/remaster-pipeline.md#editing-the-original-texture)) | RR3 chain cap: moss by the ground 3,8% against 21,3%, the reviewer refused |
| `market-15` | `market-14`, pixel hue of the original (moss remains green, 11,6% vs. 13%), relief of the 11° butt, "pepper" of the generator is weakened | The user has accepted and included |

## Reviewer of market-14 and market-15

| Frame | Set | Two orders of magnitude | What decided |
|---|---|---|---|
| Front facade | `market-15` | PASS / PASS | All save items yes |
| facade | `market-14` | PASS / PASS | Frame, whitewash and dirt - like the original |
| Base window | `market-14` | PASS / PASS | Window and frame in place |
| Chained cap | `market-15` | PASS / REJECT — controversially |  9e default only: blocks near the ground are flat like a brick. The reviewer found the same from the original: its layout, a clear drawing shows it |

Repeat plastering by squares reviewer also sees the original.

Filmed on Mac: noon (`market-house.bench`), oblique sun in 8:00 and 18:00 (`market-house-morning.bench`, `market-house-evening.bench`). In the slanting light, the relief is comparable to the original.

## What's out

- **Generator doesn't draw realistic dirt from scratch, even from a clear pattern.** And procedural whitewashing, and pictures on the brief came out "soapy" and artificial. [Study](../../../Реалистичные%20ИИ%20текстуры%20для%20игр.md): soap gives the VAE generator, the best HD modes feed the original texture itself to the input.
- **The original editing takes away the color.** The generator makes it warmer and yellower, moss lubricates into brown, the smallest grain overdries. `edit_texture.py` returns the light spots and pixel shade to the original, and the detail leaves from editing.
- **Resource is derivative.** Entrance to the registry — `original texture <имя>`. For a remaster over Gothic, he is good for his game completely - no.

## Not done

- Reviewers R1 pp2: concept accepted to the pipeline, and textures model was sued immediately in the game (R3). The same gap in `harbour-hut`, so `remaster.py check --stage done` does not miss them.
