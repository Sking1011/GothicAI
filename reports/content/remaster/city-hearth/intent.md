# The original idea: kitchen and hearth

Asset `city-hearth`, set of items, line 18 [line](../../../../docs/remaster-pipeline.md#rework-queue).  2026-10-31 user request: "The soup pot could be made rounder. Detalization of the fire itself to make ... those items that can be seen that they have little budget for polygons". From the list of poor by polygon items, the user chose the set Kitchen "and hearth".

Sources:
- original 20 cameras ([cameras.json](cameras.json), [`city-hearth.bench`](../../../../scripts/content/city-hearth.bench)), noon, normal FOV, NPC hidden, filmed on Mac (Ryzen was busy queuing), `~/.local/share/gothic-ai/remaster/city-hearth/survey/original*/`. List — [original.jpg](original.jpg);
- geometry – mixes and base models (`meshes/<ВИЗУАЛ>.glb`, `models/<ВИЗУАЛ>.MDL|MDM|MDH.json`): dimensions, triangles, nodes, textures by parts;
- positions - `worlds/*/vobs.json` base; near-points give way;
- textures – `original_view.py` in native size;
- form - renders of original four-sided sluices in Blender, only for yourself.

The original frames and textures are not provided to the generator.

![Original in its Places](original.jpg)

## What's in the kit

Substitution - by name of visual through `meshes/meshes.json`. Mobs (`.ASC`, `.MDS`) are replaced with the preservation of the nodes `ZS_POS*` and `BIP01 FIRE`: they are NPC, they are boiled and warmed, they burn fire.

| Visually | Purpose | Copy: City / NW / The whole island | Dimension, m (w x g x in) | Treug. | Textures |
|---|---|---:|---|---:|---|
| `CAULDRON_OC` | pot with soup, mob | 2 / 6 / 18 | 0,86 × 0,86 × 0,80 | 66 | `MOMESMELT01`, pottery — `OWODWAT_A0` |
| `FIREPLACE_GROUND` | bonfire | 2 / 5 / 27 | 1,11 × 1,22 × 0,17 | 150 | `MOSTSTONES02`, `NCODFLGREY01`, `MOWOWOODS01` |
| `PAN_OC` | tripod-pan over the fireplace, mob | 3 / 6 / 13 | 0,88 × 0,80 × 0,40 | 252 | `MOMEMETALS01`, `_03`, `MOWOWOODS01`, stones and ash as high as |
| `OC_FIREPLACE_V5` | chain-boiler | 3 / 7 / 23 | 2,16 × 2,43 × 3,34 | 142 | `MOMEBRAZIER`, `MOMECHAIN01`, `WAT_A0` |
| `NW_MISC_FIREPLACE_01` | fire: ring of stones, logs, coals | 9 / 46 / 90 | 2,02 × 1,88 × 0,90 | 1 144 | `NW_NATURE_STEIN_06`, `NW_NATURE_BARK_01`, `MOWOFIREPLACE01` |
| `DT_FIREPLACE_V1` | boiler-fry | 4 / 4 / 12 | 0,87 × 0,89 × 0,90 | 304 | `MOMEKETTLE01` |
| `STOVE_NW_CITY_01` | kitchen-stove with a cap, mob | 26 / 36 / 38 | 1,00 × 1,00 × 2,30 | 116 | `OBJ_CITY_STOVE_01`, `_02`, `OBJ_CITY_GALLOW_01` |
| `NW_CITY_FIREPLACE_NORMAL_01` | fireplace | 23 / 24 / 24 | 2,42 × 1,50 × 3,00 | 108 | `OBJ_CITY_BOULDERPOOR_01` |
| `NW_CITY_FIREPLACE_LARGE_01` | fireplace | 14 / 21 / 21 | 3,63 × 1,40 × 3,65 | 122 | `OBJ_CITY_BOULDERBIG_01` |
| `NW_CITY_FIREPLACE_LARGE_02` | fireplace | 4 / 4 / 4 | 5,43 × 1,40 × 4,09 | 122 | `OBJ_CITY_BOULDERBIG_02` |
| `NW_CITY_FIREPLACE_LARGE_021` | fireplace wide, low | 4 / 6 / 6 | 5,43 × 1,40 × 3,10 | 122 | `OBJ_CITY_BOULDERBIG_02` |
| `FIREPLACE_NW_LAMP_01` | street lamp on a pole, mob of fire | 43 / 43 / 43 | 0,40 × 0,36 × 3,22 (and that's 1,25 underground) | 96 | `OBJ_CITY_STREETLAMP_01`, `_02` (alpha-pattern) |

"The whole island" - Khorinis, Yarkendar, Valley of Mines and Dragon Island together. The model stands in all places of the visual at once: the fire - in 90 places, fires, in 27, tripod, in 23. It is a common subject as a general material (rule O1 [art-bible](../../../../docs/khorinis-art-bible.md#general-materials)): it is made according to the original design for all places, and the one-quarter rule does not move it.

## Setting

Fire in poor port city. Cook on the street by huts and in the kitchens of houses, warm up by the fireplaces, at night the streets are illuminated by oil lamps on poles ([art-bible](../../../../docs/khorinis-art-bible.md#whole-town)).

- **Edda's cauldron**, poor Quarter ( `NW_CITY_HABOUR_POOR_AREA_CAULDRON`, 24,2 / −63,2 m). Edda brews fish pottery for the poor here. The boiler stands right on the bonfire by the stone wall, in the shade. In the frame almost black: body `#0E1114`, belt `#13181E`, soup `#172436`, stones of the fire `#2D241F`. Trampled earth in the sun next to the `#574D3A`, wall in the shadow — `#101213`.
- **Pot in port**, yard by the hut (point `NW_CITY_PATH_HABOUR_13`). Next to stumps, wood, second boiler without fire.
- **Fishermen's pan** — on the road to the ship (`NW_CITY_WAY_TO_SHIP`), under the canopies for nets, on light trampled ground; bonfire `#7A5D3A`.
- **Tripod over the fire** — near the lighthouse, in the sewers (thieves' guild) and outside the city in the camps of bandits. In the frame above the fire hangs a boiler, from below burning fire.
- **Roast with boiler** — cottage-town lower-town (`NW_CITY_RAUCH`). It stands on the ground and pavers, coals smolder under the boiler.
- **Kitchen stove** — 26 kitchen: Coragona tavern, port huts, upper quarter houses. Stands at the stone wall under the cap, next to the lapwood, barrels, candle.  `#4C2714` box, `#834B19` copper cap, candlelight wall `#623F20`.
- **Fireplaces** — living rooms: at Bosper, at the blacksmith Garad, at Leomard, the port tavern, the house of the upper quarter. Wide fireplace of the upper quarter - from light hewn stone with a carved cap. Stone of large fireplace `#4C3923`, fire in the furnace `#7D592D`.
- **lamps** — along the main street of the lower city and all the streets of the upper quarter, 43 pieces. During the day, a dark `#161A1B` column on a `#665D37` paving stone, at night a warm fire in a lantern.

## Main feature

Every subject has its own. Numbers from the measurement of disturbances.

- **Cauldron** — bald-bellied iron cauldron 0,80 m high. Smack profile:
  - flatbed   0,70 m;
  - widest place 0,91 m high 0,32 m, that is, on 0,4 height;
  - throat ⌀ 0,66 m on 0,68 m;
  - the collar opens up to   0,78 m at the edge.

  Height to width — 0,88. Two riveted belts: under the collar and at the bottom. The boiler stands at the bottom right on the stones of the fire, without legs and bows. The boil is poured almost to the edge: the surface at 0,715 m, at 0,085 m below the edge, above the throat. First measurement after R1 wrongly 0,57 m; level checked on top of water mesh 2026-10-31.
- **Fireworks** — rag-ring 8–9 angular stones 1,1–1,2 m, up to 0,16 m. In the middle, a low pile of ash and coals, smoldering orange.
- **Pan** — kakaka 0,88 m, height 0,11 m. Above it is a tripod of three dark wooden bars: at the bottom they stand at 0,5 m from each other, at the top they converge with a pyramid 0,4 m high. On top of it flat-pan 0,33 m, less than half the ring, with a wooden handle sideways.
- **Tripods** — three thin poles about 3,3 m long, brought together at the top, arranged on 2 m. From the top on the chain hangs a boiler of the same kind as the brazier, about 1 m above the fire.
- **Fire** — ring 14–16 big-grey stones 1,9–2,0 m. Inside a hut of 6–7 logs with bark up to 1,2 m, height 0,9 m. Underneath them are red embers in the ring.
- **The roast** — iron bowl with coals on three short legs, on it an octagonal boiler 0,87 m. The boiler occupies the upper 2/3 height.
- **Kitchen stove** — cast-iron box 1,0 × 1,0 × 0,9 m on four short bars:
  - there's a round burner with a bar, and there's fire through it;
  - front-door;
  - corner-wise crotch-face.

  Above it on the wall hangs a trapezoidal cap to 2,3 m, between them a dark shelf. Color - rusty iron, cap lighter, copper-red.
- **Fireplaces** — stonework. Below the furnace with a shelf cornice, above it a tapering cap-pipe to the ceiling, in front of the furnace a stone slab. Fire in the fireplace.
  - small: 2,42 m wide, 3,0 m high, furnace rectangular;
  - large: 3,63 × 3,65 m, the furnace has beveled corners;
  - wide: 5,43 m, the furnace has beveled corners. Upper quarter - light hewn stone with carved cap.
- **Lantern** — cast-iron pillar about 2 m above the ground with rivet belts on an octagonal cabinet. At the top, a four-sided lantern-trapezia with a forged pattern of a bunny on all sides and a pyramidal cover.

## Silhouette and proportions

Dimension, origin of coordinates, nodes and number of attachments - as the original, according to the table above. The model is on the same plane. The boiler stands on the fire, not above it: so they put the world, the boiler and fireplaces are separated by 0,6 m. The lamp goes underground at 1,25 m: so it stands on the slopes.

## Original features by intent and constraints

| Damn it | Class class | Action |
|---|---|---|
| squirrel-shaped | restriction | squirrel edges, belts with rivets in volume |
| cockle-black, greenish iron | design | keep up |
| soup - a flat disc with a texture of water | restriction | thick-brewed; colour - see "Proposed derogations" |
| firestones - cubes-multifaceted | restriction | stones of different shapes, smoked from the inside |
| coals and ash are drawn on a cone | restriction | coals and charred logs in volume, ash around |
| fireplaces are faceted bars | restriction | logs with bark, burnt ends |
| squats and squats under the squats | restriction | slender poles, tied and bound by rope |
| chain--flat stripe with texture | restriction | chain-link |
| plate - a cube with a drawn door and burner | restriction | door, flap, burner, curls, legs in volume |
| slab cap hangs separately, copper-red | design | preserve |
| fireplaces - flat slabs with masonry in texture | restriction | cornice, cornice, furnace depth |
| fireplace - black plane | restriction | squash, squash, and under |
| wide fireplace of the upper quarter is lighter, with threads | design | preserve |
| lamp-pattern-alpha on flat faces | plunder | pattern remains fine-lace; frame and lid |
| everything is dark, fire is the only light | design | preserve |

## Ambiguities resolved by our own design

- The number of stones, logs, rivets and links, the shape of each stone is solved within the sizes above.
- **Fire** — engine effects (`FIRE`, `FIRE_SMOKE`, `BIP01 FIRE` nodes) not the model. We don’t change them, the model only leaves a place for them. Coal is part of the model.
- **Same pot** hangs on a tripod and stands on a roast. The original has different textures of the same kind, we have one boiler model in three items.
- **Plate cap** the original has a part of the same mix, although it hangs separately on the wall. It's still part of the visual plate.
- **Light.** Lights and fireplaces shine with the engine light. The new light sources do not add.

## Contrasts to preserve

- **Poor, but in the business.** Boilers are smoked and broken, but whole: they are boiled every day. Not new, not polished, not rusty through.
- **Darkness.** Boilers, stoves and fireplaces are dark; fire is the only bright spot. Do not lighten iron and stone.
- **The kitchen is soot.** Above the furnaces and burners soot, shelf and cap smoked.
- **Lantern is a sign of order.** The lights are only in the lower city and upper quarter. They are more well-groomed than the rest of the set: wrought iron without rusty streams.

## District rules

- **P1constant dampness.** It concerns the Edda boiler, the boiler in the port, the brazier of the poor quarter and the fisherman's pans. But these visuals are in the forests and in the valley of the mines. The dampness of the model is no more than that of the original. The moss is only on the lower stones of the fires1.
- **NN1B1** — half-timbered. It concerns the place of fireplaces and plates, but not themselves: fireplaces and stoves are in all quarters.
- **Light of the city** ([art-bible](../../../../docs/khorinis-art-bible.md#whole-town)): at night, oil lamps on poles, warm light from the doors of taverns.

## Preservation checklist

Atomic yes/no "questions" for blind couples. The object that is not in the frame is "not visible".

1.  1 and 2 kits are in the same seats, the same sizes and the same landing? If not, which is different.
2. The 1 and 2 boiler is a buffet dark iron boiler with an extended collar and belts, standing right on the stones of the campfire, without legs and without a bow?
   2a. The ratio of the height of the boiler to the width of the belly is within the limits ±10 %? Name both meanings.
   2b. The collar at the edge opens almost to the width of the belly (in the original 0,86 from the belly) on 1 and 2?
3. The boiler on 1 and 2 poured almost to the edge?
4. The fire on 1 and 2 is a low uneven ring of stones with smoldering coals in the middle, the same diameter?
5. The frying pan on 1 and 2 is small and flat, less than half a ring, on top of the tripod pyramid above the campfire, with a handle sideways?
6. Tripods on 1 and 2 - three long thin poles, brought together at the top, with a boiler on a chain above the fire?
7. Fire on 1 and 2 - a ring of large stones with a hut of logs inside and coals below them, the same diameter and height?
8. Roasting on 1 and 2 - bowl with coals on short legs with boiler on top?
9. Plate on 1 and 2 - box on legs, in the upper edge of the burner with fire, in front of the circular door, above it a cap on the wall?
   9a. Plate on 1 and 2 of the same color family: rusty brown iron, lighter cap and red box?
10. Fireplace on 1 and 2 - stone furnace with cornice, above it tapering cap-pipe to the ceiling, in front of the floor stove? Same width and height?
    10a. The shape of the furnace opening (rectangle or beveled corners) on 1 and 2 one?
11. Lantern on 1 and 2 - dark pole on an octagonal tube with a trapezoid lamp with a wrought-iron pattern and a pyramidal cover, the same height?
12. Iron and stone set on 1 and 2 of the same tone within ±25 % of brightness? If not, where is the lighter.
13. Everything else in the frame on 1 and 2 is the same?

## Properties of our frame

Must be true in our image regardless of the original. Reviewer checks each image separately.

P1. The boiler on the bonfire and the pan are round: on the contour there are no visible faces. The boilers of the brazier and tripods are octahedral, like the original, but the faces are even, and the ribs are rounded.

P2. Stones of fires and fires are read with a crushed stone of different shapes, rather than the same polyhedrons or smooth pebble balls.

P3. Coal, ash and logs are read in volume: burnt ends, glowing coals in the cracks, gray ash at the edge.

P4. Fireplaces are three-dimensional: seams and protrusions of stones are visible, the furnace has a depth.

P5. No "fantasy utvari": glossy copper, pure new iron, runes and skulls, light framing of the edges.

## Deviations

None.

## Proposed derogations

User decision; we do it like the original before it.

- **Soup instead of water.** The original boiler has bluish-gray water (`#172436` in the shade): this is the texture of water. Edda's got fish soup in the pot. I offer a thick brown brew with chunks and greasy spots of the same tone in the shade. The user called the soup himself: "a boiler with soup".

## Workflow

Twelve visuals – three waves, each has its own concept, its own gate and its own reception in the game:
1. **Open fire** — boiler, fire, pan, tripod, fire, brazier. Common stone, coals and iron boilers.
2. **Homes** — stove and four fireplaces. Common masonry and soot.
3. **Lantern.**

Triangle budget – guideline, exact gives price threshold C1:

| Subject matter | Budget |
|---|---|
| pot | 2 500 |
| fire-blower | 2 000 |
| pan | 2 500 |
| tripod | 3 000 |
| fire | 4 000 |
| frill | 3 000 |
| plate | 3 000 |
| fireplace | 3 000 |
| fireplace | 4 000 |
| lamp | 2 000 |
