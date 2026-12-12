# The field of bread from above: why the lattice and how to replace it

2026-11-20. A user on the frame from above: "the ears in the distance look strange," asked for a concept view from above and
I suggested trying other technologies. Continuation ["Living field"](alive.md).

## 1. What's wrong now

Rye collected from cards ([`crop_field_set.py`](../../../scripts/content/crop_field_set.py)): row - three vertical
 1,5 × 1,6 m cards and five inclined "leafs" of 75 × 40 cm ears. Rows are through 30 cm, transverse - through
75 cm. No level of detail.

- **The vertical card on top has no area.** From above, there's a line left; rows and cross-rows give
  lattice with step 30 × 75 cm.
- **The leaves of ears are read by shingles.** On the sheet is drawn 22–30 ears on the side. The sheet below the 42–68° is visible
  top plane 75 × 35 cm with striped image; per square meter of such sheets about twelve, and they
  fall over.
- **The eye is waiting for another.** The real rye on top is a pile of thousands of ears, leaning in one direction, with strands
  wind and stains; it's not flat.

## 2. Purpose: concepts

Three `image_gen` concepts by scene colors (outside git, `~/.local/share/gothic-ai/crop-fields/concepts/`, prompts next to each other
in `q-top-*.md`):

| File | Type | What does it ask |
|---|---|---|
| `onar-top-high-1` | with 10 m along the strip, the angle of the user frame | pile without ground clearance, wind strands 2–5 m, blotches of lying, torn edge with shadow at the foot |
| `onar-top-plan-1` | plan 35 m | stripes like velvet and pile: cloudy spots of tone, dark border on the shadow side, no rows, no grid |
| `onar-top-near-1` | with 3 m edge | we see each one of them, and then they are all in the same shape |

The user has not yet accepted the concept.

## 3. How other projects solve this

Open source research;  Ghost of Tsushima and Horizon are not available for reading
number-retelling.

| Reception | Whoa | From above and far | Price and traps |
|---|---|---|---|
| Stem geometry, instances of cells with levels | Ghost of Tsushima | no planes at all | 83 thousands of grass blades per 2,5 ms per PS4; level change visible without transition |
| In the distance - fewer stems, but wider | Ghost of Tsushima | thinning | need a smooth transition of the tops |
| Far view in the ground: the land under the sowing takes a picture of the sowing | Ghost of Tsushima, Farming Simulator | there are no dark lights, the field does not end with a ring | the tone and brightness must coincide with the near view, otherwise the stage |
| Tilt cards as the camera looks down | Horizon Zero Dawn | close-up | top-shader |
| Alpha, which retains coating in mipas | NVTT, Unity | cards don't thin out | we already have (`glb_cards.write_cutout`) |
| Normal up | generality | planes do not glow separately | we already have (`NORMAL_UP 0,7`) |
| Shell layers (shell) with ribs (fin) | fur Nintendo | it's good on top, you can see the layers on the side | re-drawing grows with the number of layers; there were no ready examples in the fields |

Farming Simulator for wheat: thick geometry up to 18 m, rare up to 80 m, then the texture of the earth for each
growth-stage. None of the games found leave vertical cards with a top view.

## 4. Our engine's capabilities

| Remedy | What's there | What's not |
|---|---|---|
| Grass system ([project](../../engine/2026-11-14-grass-system/README.md)) | instances of grasses in the ring 48 m, wind, front of the gust, lightening of the lying grass, distant view of the earth, levels by links; meadow - up to 1,4 ms | height to 60 cm, no spike, color from the ground; it grows only on the landscape in texture, and the strips of the field - their meddlings |
| Theirs is in the way of `foliage`, anchor `field` | wind, depth of wall, light through leaf | the whole field is 350 thousand triangles without levels |
| Levels of your mixes (`levels`) | pristine | level-change |
| The earth is in its own (way, and) | the collector knows the strips and puts any material on them | — |

## 5. Technology to choose from

1. **Colossus geometry** — rye draws the grass system: stem to 1,4 m with a spike at the end, its color, growth
   field strips, distant view in the ground. It coincides with the concept and near and above; grass-wave
   eat. This is a work in the engine for a few days and a new frame price: it must be measured on a solid field.
2. **Shells** — 4–8 horizontal layers above the ground strip with a picture of ears on top, along the edge of the strip remain
   wall-card. Just content and a little shader; and it's a pile on top, but from the height of the human being, the layers are visible in stripes
   redrawing grows.
3. **Small strands on the cards** — previous rows, but instead of five sheets, sixteen strands of 12 cm and 3–5 ears.
   Just the assembler. Sample - in section 6.
4. **A distant view in the ground** — the land of the rye strip in the distance takes the tone and the picture of the pile, and the cards beyond 60–80 m do not take the tone and picture of the pile
   paint. Needed for any of the ways 1–3: it removes the dark gaps and the price of the far field.

## 6. Sample: small strands

 `crop-field-10` set (outside git), one `crop-onar-top` run on Ryzen, frames —
`~/.local/share/gothic-ai/crop-fields/onar-top-1/`.

![Same band with 30 m: | ear sheets small strands](shots/top-pairs.jpg)

**No difference.** The strip with 30 m looks the same: the same oblique planes overlap. So, the "tiles don't" come from the leaves
ears, and rows themselves: vertical cards with a width of 1,5 m with a picture of stems from the side. When viewed under 30–50° to
each of them is visible on the ground, and they stand through 30 cm. The rows on top of them are lost.

The collector's editing was not included in the code. The new test bench’s `high`, `plan` and `near` cameras hit arable and stubble, not rye:
they need to be moved before the next shoot.

**Conclusion.** Editing cards the view from above is not treated: the plane of the stems remains a plane. You need a 1 or 2 path from
 5, and with any path 4. The offer of the host is the 1 path with the 4 path: this is how games from the 3 partition, the system, do
grass already knows the wave of gust of light (what did not come out in [step B](alive.md)), and the price of the far field goes into the ground.
The choice is up to the user.

## 7. Accepting the next step

- Couples "concept | game" from the same three heights (3, 10, 35 m) above the rye, one run.
- Clip of a gust from above: the type of movement is taken by the clip, not by the frame.
- The man is not as strong as the man in the verse A.
- Price - one common measurement after the merger, on a solid field.
