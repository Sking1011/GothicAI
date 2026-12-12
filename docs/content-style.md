# Content style guide

The user approved this guide on 2026-10-19. All generators use the prompts, palette and dimensions here so the assets look like parts of the same game. See [the content overview](own-content.md).

## Mood

The setting is a poor port in an island colony in the late Middle Ages. Everything is old, handmade and repaired many times. Salt damp, hearth smoke and dirt underfoot shape the appearance. Avoid a picturesque medieval town or glossy fantasy look.

## Palette

- Dark and warm, saturation low. Stone gray-brown, wood dark brown, in the sun weathered to gray. Plaster dirty white or ochre, not pure white. The roof and the earth are the darkest.
- Bright colors - only small spots on the fabric and paint; they're not in surface materials.
- Target middle color: three `target_oklab_l/a/b`: OKLab from the average **linear RGB** of the original, D65. Only mip 0 pixels are counted alpha ≥128. The pixels remain in the memory of the decoder; numbers out. `material_colour.correct_mean_colour` selects three uniform linear amplifications with the clipping in mind and remeasuring the saved 8-bit PNG. Admission of the average 0,005 per linear channel RGB. The target color takes precedence over the previous brightness number; spatial layout does not change.
- Recipes without a target color retain `target_luminance`: average linear brightness, early sets with alpha weight, city-3 – in visible pixels. The total multiplier RGB brings its albedo to this number. Class Range Below - Guideline; exit only noted. Landmark: linear 0,10 ≈ sRGB 89, 0,20 ≈ 124, 0,35 ≈ 160.
- Mean HSV saturation S (averaged over pixels) is at most 0,30 for every class except `roof_tiles`, where it is at most 0,25 **for recipes without a target color**. After adjusting brightness, the pipeline shifts colors uniformly toward gray at the same linear luminance until they meet the limit, without repainting. The saturation limit does not apply with `target_oklab` because it would distort the measured average color. For textures with alpha, adjustment and mean checks consider only the visible area.

## Building before texture

Performance - modern: what is dictated by the original 2002 iron of the year, we do as in life by means of our engine ([original spirit, contemporary performance](remaster-pipeline.md), user, 2026-11-01).

**The goal is the same Gothic, only better done** (user-generated 2026-10-21). The idea, proportions and mood of the building take from the original:
- what is the house and who lives in it;
- what is the main part of the window, and how big is it relative to the wall;
- how much is the house crooked and how much moss there is on it.

We look at the original game and describe it in words and numbers. The original drawing is not retold, and its pixel generator does not receive. His own - execution: drawing, material, details. It should be better in craft: clearer, more believable, more whole. In the pair "original | our" the building is read in the same place.

We do not "improve" or invent anything. Derogation from the original design is done only with the consent of the user. An example of an error: the port hut has a small window with shutters instead of a large window in a wide boardboard with lead glazing, and the hut itself is flat instead of rickety.

Procedure, user gate, reviewer and storage of artifacts — [pipeline](remaster-pipeline.md). Therefore, the concept of the building begins with a description of the original plan by the game frames: parts of the building, their size, the main detail, the mood of the quarter. Next on it is the concept of the building: who built it, how the frame is arranged, what the filling is from and how it ages. Then the concept of the facade by the size of geometry; after the adoption of the texture is obtained as edits of this concept in the same thread. [The market house](../reports/content/2026-10-market-house-concept/README.md) — first-set.

The painted tree does not duplicate three-dimensional beams: a heavy tree sets the geometry, light struts and scaffolds - texture. At the edges of the repeatable module, half of the rack is drawn so that the joint gives one whole. The color is the same for each building material: the beam sets the standard of oak, the stone receives general linear reinforcements, and the painted oak and plaster are separated by a soft mask of brightness with one threshold on the panel. Each group has its own three common reinforcements; oak in all textures remains one tone. Numbers serve as limiters; fitting a part does not replace the integrity of the building and check in the game.

## Size of details and direction

The pilot only stores the original number: `target_period_u_uv/v_uv`, their values in meters `target_period_u_m/v_m`, `target_direction` (`U`, `V`, `none`) and confidence 0–1.  0 period means no reliable spectral peak; direction - the long axis of boards or stripes, and not the normal to the strip. U going right, V down the picture. One function of `material_measures::measure` uses the original decoder and check your picture. Spectral peak describes a repeat of the pattern; for a composite panel, it can describe a large structure rather than a single stone.

The new `material_scale.py` calculation starts with a class tile, then selects an integer number of parts per tile and one `scale`. If `k=1/target_period_uv`, `n` is the number of parts on its tile, the size of the part after scaling is equal to `uv_m_per_unit_median/(scale*n)`; it shall be equal to `uv_m_per_unit_median/k` within ±15% for each measured axis. Modules, panels and stripes retain `scale=1`, `n=k`. Zero doesn't turn into a fictional size. For the finished picture, its `p` period is measured: the appropriate scale satisfies the image `p/(target_period_uv*1,15) ≤ scale ≤ p/(target_period_uv*0,85)`. Empty U/V crossing requires new drawing; the change of direction is not corrected by a single scale. After generation, repeated measurement and direction check are required. [ 71 line numerical plan and 58 albedo check](../reports/content/2026-10-pilot-measures/README.md); current saved sets are not repackaged by this plan.

For `NW_CITY_ROOF_INSIDE_01`, the physical relationship U:V — 14,48:6,42. The future assembly of three overlapping square modules on the **1536×681** canvas, with a single layout of beams and boards, then one resemble for square UV storage, was selected. The proportion of the original pattern relative to the physical panel differs by less than 0,1%, limit — 1,25. Bringing the finished correct rectangle to the square for storage is offset by the physical UV panel. One original square, like 1536×1024, would require stretching the pattern beyond the limit. In the step of measurements, images are not generated.

## Wearing

Dirt and dust in the seams and crevices. Moss and algae at the bottom of the walls by the water and in the shade. A hoard at the hearths and over the doors. Cracks, cracks, uneven seams, different sizes of stones and boards. Nothing new or flat.

## What we avoid

- Clean and new; flat-painting, as in a modern house; stone-like.
- Pastel and colorful stones.
- Shadows, highlights and volume baked in color: color is only color, relief gives a map of normals.
- Inscriptions, logos, coats of arms, symbols.
- Recognisable Motives of Specific Textures Gothic. Description of the material is ("general hewn masonry, dark, wet at the bottom,")not a retelling of the original drawing.

## Material classes

For homogeneous materials below the tile is the initial reference point of the physical size of the tiles in meters. The saved sets are used `scale = UV-медиана из переписи / плитка`; the new plan specifies the scale along with the number of details in the rule above. For architectural modules, `scale = 1` is valid from "the section Idea before the material". Brightness - range of average linear brightness of albedo. Roughness - a guide for the filter.

| Class class | What | Tiles, m | Brightness | Roughness | The core of the (prompt.) |
|---|---|---:|---|---|---|
| `cobble` | cobblestone pavement, stones 10–20 cm | 2 | 0,10–0,20 | 0,75–0,90 | rounded cobblestone street pavement, irregular stones with dirt-filled joints |
| `flagstone` | embankment and floor plates, 40–80 cm | 3 | 0,12–0,22 | 0,70–0,90 | irregular worn stone flag slabs of different sizes, uneven joints filled with dirt and mud, chipped and sunken edges, not a regular grid |
| `masonry_dressed` | hewn masonry of the city and port walls, blocks 30–60 cm | 3 | 0,12–0,22 | 0,75–0,95 | dressed stone block masonry wall, irregular courses, weathered mortar |
| `masonry_rubble` | buttercup: basements, dungeons, foundations | 2 | 0,08–0,18 | 0,80–0,95 | rough rubble stone wall, uneven fieldstones in thick mortar |
| `plaster` | plaster | 2 | 0,25–0,40 | 0,85–0,95 | old lime plaster wall, off-white to ochre, uniform weathering with small stains and hairline cracks evenly spread, no large stains |
| `planks_floor` | floorboard, 15–25 cm | 2 | 0,06–0,14 | 0,60–0,85 | old wooden floorboards, worn, dark grime between boards |
| `planks_wall` | boardwall, vertical boards | 2 | 0,06–0,14 | 0,70–0,90 | vertical weathered wooden plank wall, gaps, nail marks |
| `timber_beam` | beams and logs | 1,5 | 0,05–0,12 | 0,65–0,85 | dark old timber beam wood grain, cracks, adze marks |
| `roof_shingle` | rag-tag | 2 | 0,05–0,12 | 0,80–0,95 | weathered wooden roof shingles, overlapping, moss in places |
| `roof_tiles` | roofing-tiles; the city's `ROOF_04` has gray stone plates | 2 | 0,08–0,16 | 0,70–0,90 | weathered grey stone roof slates, overlapping courses, dark joints, lichen |
| `thatch` | straw | 2 | 0,08–0,15 | 0,90–1,00 | old straw thatch roof, grey-brown, compacted |
| `dirt_path` | trampled earth, roads and courtyards | 3 | 0,07–0,15 | 0,85–1,00 | soft packed brown earth road, cart wheel ruts and hoof prints, scattered straw, sparse small pebbles, continuous soil surface |
| `mud` | slug lowland | 3 | 0,05–0,12 | 0,55–0,85 | wet dark brown mud ground, shallow puddles, hoof prints, scattered straw, continuous soft soil surface |

Recommended regimes of homogeneous classes with permitted antirepeat:

| Class class | Anti-repetition |
|---|---|
| `cobble` | `rotate` |
| `flagstone` | `rotate` |
| `masonry_dressed` | `offset` |
| `masonry_rubble` | `rotate` |
| `plaster` | `rotate` |
| `planks_floor` | `offset` |
| `planks_wall` | `offset` |
| `timber_beam` | `offset` |
| `roof_shingle` | `offset` |
| `roof_tiles` | `offset` |
| `thatch` | `offset` |
| `dirt_path` | `rotate` |
| `mud` | `rotate` |

Antirepeat is set by `antitile` field of `materials.json`: `rotate` allows random tile rotation, `offset` retains the direction of masonry, boards and roofing. `antitile_cell` — cell size in tiles units (by default 1,0);  `antitile` or `off` absence leaves a normal repeat.

For the pilot `city-2` homogeneous `include` use the class mode from this table and `antitile_cell = 1`; the rest of the solutions are used `off`. This is a clear decision of the pilot: the previous `anti_repeat` values in CSV do not change. Modules are always scaled 1. The main table of materials saves six columns that read `generate.py`.

Metallicity in homogeneous classes of the stage 1 — 0. Classes are added as the stages progress; classes of panels, stripes and modules are listed separately below. The `city-2` pilot includes only six additional composite textures at home by the market and all 16 `include`, all 22 unique replacements.

## Prompt

For homogeneous material with a solution `include`:

`<class core>, <state from record>, late medieval poor harbour town, weathered, damp, grime in the cracks, muted earthy colors, evenly distributed small details, no large isolated features, seamless tileable texture, top-down orthographic view, even overcast light, no shadows, no highlights, no text, no logos`

For soil classes (`dirt_path`, `mud`) common tail - without `grime in the cracks`.

For such material, the state is distributed evenly throughout the tile, without specifying the position. For `panel`, `strip` and `module` solutions, the part role, wear location and the corresponding view limitations of the section below are used instead of the uniformity and overall seamlessness requirement. Common are the palette, even light and the absence of shadows, glare, inscriptions and logos. The common tail of the module specifies architectural material albedo texture, surface fills the entire image,  background – the surface must fill the image, without an object on a separate background.

The state of the record is a few words on the texture ("patchy moss", "soot stains", "salt stains",)so that the adjacent walls don’t look like the same texture. Generator - built-in `image_gen` Codex, text only; maps - your own filter ([comparison FLUX](../reports/content/2026-10-imagegen-ab/README.md)). FLUX.1-schnell — escape.

All prompts have a ban on baked light: "flat albedo only, no painted shadows, no shading under beams or overhangs, no dark contact lines, no ambient occlusion, no highlights". Shadows, shading at contacts and volume gives render (normal map, AO filter, game light); they are painted in color, they double and do not move with light.

### Pilot pattern

 2, **not-so-rule**: will become the main template only after acceptance by the user. For seven `pilot-b` / `pilot-c` materials, this pattern is used instead of the common tail and the long list of negatives above. Each item is a short signed line; the purpose of the material and the physical layout is more important than artistic epithets.

```text
Asset type: <albedo material for its specific in-game surface; tile or complete architectural module>.
Subject: <substance and functional parts of the surface>.
Medium: calibrated photographic material scan strictly from above, camera perpendicular, surface filling the image edge to edge.
Lighting: even shadowless diffuse illumination, identical exposure from corner to corner.
Weathering: <rain / footsteps / soot / coastal moisture causes fine wear and pigment>, small details evenly spread across the entire tile.
Tonal variation: neighbouring elements differ in value; small pigment marks and wear traces are evenly spread across the tile, without one broad dark or bright patch.
Colour and value: <medium-dark colour in words>, average sRGB <#hex converted from target_oklab>.
Layout: <count across U and V from scale-plan.csv, long-axis direction, physical tile size; fixed parts of modules>.
Constraints: seamless on <measured repeat axes>, no text, frame, loose objects or perspective.
```

Mud and moss in the seams - permissible pigment. Light is described positively; A list of shadows under each beam is not added. For `tiled`, wear is shallow and distributed throughout the tile, with no large single spots and a bottom "more gradient". A module or panel has a single object, so the frame is mud-free. "Frame" in Constraints stands for decorative frame; the Subject/Layout structural binding is maintained.

Hex — sRGB-encoding the reverse conversion of `target_oklab` to the average linear RGB, rounded to 8 bit for the prompt text. After generation, the exact channel correction to the numerical target is applied, the tolerance ≤0,005. The color name and hex do not replace this control.

Layout takes **both axes scale** from [step-plan 1](../reports/content/2026-10-pilot-measures/scale-plan.csv): for example, two boards across V, long boards go from left to right; for paving - 5×5 stones; for steps - six horizontal rows. The zero measured period does not become a mandatory number of details. For `ROOF_INSIDE_01`, one square source module is docked into three square modules with overlap on canvas **1536×681**; the original composition retains the proportions (stretching 1,0, limit 1,25), then one re-semble translates it into square UV storage. The camera, number of parts, direction and result of the meter are checked regardless of the text of the request.

 [iteration 2](../reports/content/2026-10-quality-pilot-2/README.md) output: with scale 1, the host sets the number of parts according to the original, and the generator receives only text and dimensions in centimeters on each axis; check the visible score of our picture with tolerance ±20%. The spectrum remains a reference: at the inner roof it gives 10 instead of the visible 19 rows. Seven materials pass counting and color; Marigold only on the flag after the color, 50/50 in linear RGB and re-adjustment of the color retain the steps, but do not remove the four flags. The pattern above remains experimental.

 [iteration 3](../reports/content/2026-10-quality-pilot-3/README.md): `Tonal variation:` string defines the differences between neighboring elements and the distributed fine pigmentation.  50/50 is replaced by a low-frequency correction IID; then the contrast and the three scales of the detail are adjusted to the original numbers while maintaining the middle color. The max(R,G,B) shoulder with a common multiplier eliminated the cropping of 14/14 pilot materials. The score and the color pass 7/7 both sets have all four texture goals at the same time 2/7 and 4/7. On the old source 3a the new treatment has already raised the game detail of the facade from 0,7444 up to 0,9873 and step 0,8093 up to 0,9480; the new 3b source was 0,9951 and 0,9788. Both sets pass the 0,90 threshold, but the full frame metric and detector flag do not replace viewing a separate albedo. The pattern remains experimental.

## Alpha materials

In `city-3`, there are three panels with cutouts: `NW_CITY_FLAG_01.TGA`, `NW_CITY_IVY_BORDER_01.TGA` and `NW_CITY_IVY_FULL_01.TGA`. Built-in `image_gen` gets only text and `transparent_background=true`: you need a real RGBA with clear gaps, without a drawn chess substrate. The form and direction of filling follow the idea of the panel; seamlessness does not apply to them. The ban on baked lights is maintained.

Visible pixels — `alpha >= 0.5`; the mask becomes rigid after scaling, 0 or 255. The proportion of visible pixels must differ from the original scalar `target_coverage` by no more than 10 percentage points. Brightness in `target_luminance` and saturation are checked only on the visible part. The RGB color continues under transparent pixels from the nearest visible edge (`RGB dilation`) so that the filtering does not create a dark border.

Albedo it is only packaged in DXT5 when the actual clear cutouts are; the completely opaque RGBA remains DXT1. Every mip gets a hard mask again; when the coverage falls below the mip 0 coverage minus 10 percentage points, the alpha is strengthened, then the RGB expands again under the cutouts. Small ones mip discreteness can increase coverage. The current alpha pass is only albedo: normal and ORM are stored in the source cards and packaging, but are not involved in this pass.

## How do we accept

Sets, not files: a sheet of materials set and pictures from the game day and night at the points of the test bench. The user accepts the entire class; a comment on one material - editing its record and new generation.

## Idea before material

2026-10-19: the first set lost the purpose of half-timbered textures. Before generation, describe the location, role and layout, then `depicts`, `colour`, `weathering` and `orientation` in common English words. The light middle of the plaster filling and the dirt near the beams make sense regarding the frame; they cannot be replaced by uniform large spots. If the frame is painted in the same texture, it is also part of the design that needs to be described. Original images are only for purpose study and are not fed to the generator.

The layout and solution of the table answer different questions. `layout=tiled` means repeating the surface; if there are several architectural parts inside the repeat, the solution is `module`, not a homogeneous material. The same rule applies to a composite beam with a bandage, a track with a trampled middle and edges, the transition of paving into the ground. Keeping the original UV rhythm: `module` always has `scale = 1`, antirepeat `off`. Shift and turn break the combination of the frame, windows, belts, steps and surface boundaries.

Replacement of the module retains the appearance and functions of its parts described by the words, not the drawing of the original. Its proportions and number of repetitions on a typical edge are taken from UV and the geometry of the place and write in a texture card. Total physical size of class tiles to module is not applicable. We make the edges seamless only in the directions of repetition; up and down, cross-borders and wear location retain their meaning. In `city-2`, the original generation is in the physical proportions of the module from the concept report, then compressed into a square map: the geometry of the game returns its proportions to the map. For `tiled`, both axes are repeated, for `strip`, length is repeated, for `panel` seamless is not required. Prompt of the composite section: core of the module class + `depicts` recording + common tail of the palette and light;  evenly distributed small details requirement is not added to it.

A homogeneous material can also have a direction: board fibers, roof covering, rows of skinning. For such `include`, the table also indicates antirepeat `off`; for non-directional material, allow `on`. Color and substance are determined by the fields of a specific record: the urban `ROOF_04` depicts a gray stone roof, so the former `roof_tiles` core about red clay has been corrected. This is a description for future recipes; existing sets are not recalculated.

Module classes ( `city-2` pilot generator uses only selected textures at home in the market):

| Class class | Purpose | Composition of words (English.) | Scope | Anti-repetition | Seamlessness | Examples of application |
|---|---|---|---|---|---|---|
| `timber_frame_tile` | half-timber | half-timber wall module: dark timber posts at the sides, rails at the top and bottom, whitewashed plaster infill, dirtier toward the frame | `1` | `off` | re-direction UV | `NW_CITY_WALL_03.TGA`, `NW_CITY_WALL_04.TGA`, `NW_CITY_WALL_05.TGA`, `NW_CITY_RICH_WALL_01.TGA`, `NW_CITY_RICH_WALL_HALF_01.TGA` |
| `framed_masonry_tile` | repeatable squirt-wall | masonry wall module: stone infill held by structural framing, a distinct base and upper boundary, damp wear toward the bottom | `1` | `off` | re-direction UV | `NW_CITY_FACHWERKBASEMENT_EMPTY_01.TGA`, `NW_CITY_INSIDEWALL_11.TGA` |
| `framed_boards_tile` | floor-board and wall-bound | boarded interior module: boards within a timber frame, dirt at joints and frame contacts | `1` | `off` | re-direction UV | `NW_CITY_INSIDEWALL_12.TGA` |
| `window_wall_tile` | window-wall | window wall module: window openings within a supporting wall, framing around openings, weathering below sills and at joints | `1` | `off` | re-direction UV | `NW_CITY_WINDOW_03.TGA`, `NW_CITY_RICH_WINDOW_01.TGA`, `NW_CITY_HAFEN_HOLZWAND_02.TGA` |
| `quay_wall_tile` | promenade horizontally | quay wall module: rough masonry above and below a continuous horizontal stone ledge, darker damp joints, worn exposed ledge | `1` | `off` | along the waterfront, if this direction is repeated | `NW_CITY_HAFENKAI_MAUER_01.TGA` |
| `roof_structure_tile` | repeatable interior roofing with frame | inner roof module: boards supported by timber members, dust at contacts and joints, smoke wear where appropriate | `1` | `off` | re-direction UV | `NW_CITY_ROOF_INSIDE_01.TGA` |
| `stair_tile` | step-group crooked and stepping-up | stair module: a sequence of treads and riser fronts, worn projecting nosings and darker recesses, preserve the geometric step rhythm | `1` | `off` | in the directions of repetition from UV, with the combination of parts of the step | `NW_HARBOUR_STAIRS_01.TGA`, `NW_HARBOUR_STAIRS_03.TGA` |
| `pavement_border_tile` | stone-paving | pavement border module: a narrow edging course borders fields of small paving stones, darker joints and worn stone tops | `1` | `off` | along the border, if this direction is repeated | `NW_CITY_PFLASTERSTEIN_BORDER_01.TGA` |
| `bound_timber_tile` | repeater wooden metal-bound | bound timber module: timber grain along the member, crossing iron bindings, wear at contacts and edges | `1` | `off` | along the axis of the beams, transverse boundaries fixed | `NW_CITY_WOODBEAM_01.TGA`, `NW_CITY_WOODBEAM_02.TGA`, `NW_CITY_WOODBEAM_03.TGA`, `NW_HARBOUR_WOOD_IRON_01.TGA` |
| `banded_metal_tile` | metal-shell belt-strengthened | banded metal module: a weathered metal body with reinforcing bands across its axis, worn exposed bands and darker contacts | `1` | `off` | round-shell U; belt position on V is fixed | `NW_HARBOUR_CANON_01.TGA`: gun-barrels and lamp-frame designs |
| `path_tile` | repeatable track with a trampled middle and less affected edges | path module: walked earth centre, grass and debris toward the margins, wear following the route | `1` | `off` | along the track, without shifting across it | `NW_CITY_DIRTYGROUND_WEG_02.TGA`, `NW_CITY_DIRTYGROUND_WEG_03.TGA` |
| `paving_transition_tile` | repeat-pass stone-paving | paving transition module: stone paving on one side merging into earth on the other, dirt gathered along the boundary | `1` | `off` | along the border, the transverse sides retain their surfaces | `NW_CITY_HAFENKAI_BODEN_TRANS_01.TGA` |

Other proposed classes of panels and strips outside the pilot:

| Class class | Purpose and location of details |
|---|---|
| `plaster_panel` | frame-bound; lighter in the middle, dirt at contact with the tree and at the lower edge |
| `timber_frame_panel` | whole wall module with a wooden frame and filling or window opening; orientation and edges fixed |
| `masonry_panel` | ground section with upper beam, masonry and lower base; dampness |
| `planks_panel` | bounded board section, door or face of the box; joints, bandage and wear belong to the edges of the section |
| `roof_panel` | roofing-line; top, bottom and direction of overlap are given by place |
| `stone_panel` | stone-filling; wear-out relative to the edges and supporting surface |
| `ground_panel` | limited area of soil, end of a track or transition of soil into paving; surface composition and boundary position are determined by the location |
| `painted_panel` | limited paint-surface; without transferring the recognizable ornament of the original |
| `iron_panel` | limited metal part or lattice; joints and corrosion with respect to edges and fasteners |
| `cloth_panel` | pendant; edges, tension, scuffs at the fasteners and dirt at the bottom |
| `foliage_panel` | flat-plane; the shape of the crown or beam is determined by the place, without the requirement of seamlessness |
| `net_panel` | whole-section; the edge and fastenings are fixed, wear at the stretched nodes |
| `rope_panel` | rope-laying; ends and curves refer to the geometry of the site |
| `timber_strip` | beam pendant; repeat only along the fibers |
| `stone_strip` | curb, stone belt or row of steps; repeat along a row, transverse edges fixed |
| `roof_ridge_strip` | roof-line; repeat along the ridge, different edges facing two stingrays |
| `plaster_strip` | narrow-minded plaster-belt; wear-out |
| `rope_strip` | rope his oxide; the interlacing is repeated along, the transverse edges retain the width |
| `iron_strip` | metal-band; repeat along, the edges and corrosion are fixed across |
| `net_strip` | long-line; repeat along the span, the upper and lower boundaries are fixed |

The panel is generated entirely under the site without the requirement of seamlessness; wear is tied to its edges, bottom or fastenings by role. The strip repeats only along its axis and is seamless in this direction; its transverse edges are fixed. Atlases from different parts are excluded from the replacement of materials and go with the model to the stage 2.
