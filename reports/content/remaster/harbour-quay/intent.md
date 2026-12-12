# Original Plan: The Port Embankment

Asset `harbour-quay`. This is the first **Texture Only** ([pipeline](../../../../docs/remaster-pipeline.md#editing-the-original-texture)) Asset: the original texture shape is correct, only the craft improves. Therefore, the concept is the original texture itself, and its editing `image_gen` is the texture.

Sources:
- original `~/.local/share/gothic-ai/harbour-quay/captures/original/` footage, [`harbour-quay.bench`](../../../../scripts/content/harbour-quay.bench) script - security cameras from `city-intent.bench`;
- meter - the city table [`city-materials.csv`](../../../../data/content/city-materials.csv): period UV, area that is drawn;
- originals in native size and ×4 (`original_view.py`, outside git).

No game footage is given to the generator. The texture of the original is edited by `image_gen`, so the resource is a derivative.

## Setting

- Embankment of the port of Khorinis: a cobbled pier of large uneven slabs, retaining wall to the water with a protruding cornice, stone curb along the edge, stairs, a timber with iron stripes. They're unloading ships, wet from the sea.
- The player sees the embankment from afar, from the ship and from the slope: a long dark wall, a light strip of cornice and curb, large slabs with greenery in the seams.

## Main feature

| Texture | Square, m² | Square, m | What's drawn |
|---|---|---|---|
| `HAFENKAI_MAUER_01` | 17 491 | 14,2 × 19,9 | Booth with uneven rows above and below a horizontal light cornice (V ≈ 0,7), seams dark and damp |
| `HAFENKAI_BODEN_01` | 7 139 | 8,0 × 8,0 | Large uneven plates (element ≈ 160 × 133 cm), seams with earth and moss |
| `HARBOUR_WOOD_IRON_01` | 2 629 | 6,8 × 1,3 | Dark boards along, iron stripes across ≈ 1,7 m, greenery and dirt |
| `HARBOUR_STAIRS_01` | 1 261 | 3,4 × 2,6 | Steps: a light erased edge over a dark stepbar |
| `HAFENRANDSTEIN_01` | 1 054 | 14,8 × 1,8 | A number of identical curb blocks (≈ 1,9 m), seams dark, moss |
| `HAFENKAI_BODEN_TRANS_01` | 229 | 4,9 × 4,7 | Plates move into the ground with grass and chips |
| `HARBOUR_STAIRS_03` | 52 | 1,3 × 2,0 | The same steps are darker, with olive coating, near the temple |

## Original features by intent and constraints

| Damn it | Class class | Action |
|---|---|---|
| few texels: on the wall of 3 pixel on 10 cm | restriction | the book is clearer, in the same way |
| dampness, moss in stitches | design (P1) | we're saving the moss |
| slab-slabs and rows of buta | design | the original layout does not change |
| curb-block | plunder | we save the layout, the editing gives each block its chips |

## Contrasts to preserve

- Old and wet, but strong stone: do not clean and do not level.

## District rules

- [P1](../../../../docs/khorinis-art-bible.md#port-and-poor-quarter) — humidity; moss is no less than in the original. Area: all textures of this asset except `HARBOUR_STAIRS_01` (climb to the upper city) and `HARBOUR_STAIRS_03` (troll temple).

## Preservation checklist

1. The layout (plates, rows, steps, blocks, stripes) on 1 and 2 is the same: the same seats, sizes and number of parts?
2. Light cornice of the wall and curb on 1 and 2 in the same places and the same width?
3. Moss and greens in the seams on 1 and 2 in the same places and approximately equally? If not, where less.
4.  1 and 2 are the same: the stone is neither lighter nor yellower? If not, where is the lighter.
5. Wet and dark (bottom wall, seams, stepping stones) on 1 and 2 in the same places?

## Properties of our frame

P1. Stone and wood are read from a game distance: chipped, grain, fiber, without soap and without a pattern of noise.
P2. The texture is no more visible than the original.

## Deviations

None.
