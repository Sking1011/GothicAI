# Khorinis art direction guide

Status: accepted by the user 2026-10-21. The user asked her to write "a text describing the city itself, its neighborhoods, its mood, its spirit, what the textures convey, what the models convey. And then, in the design of the models, you can use this Bible".

The Bible describes **originalism**: what Khorinis was designed to do in the Gothic II. The goal of the "remaster is same Gothic, only better done." ([pipeline](remaster-pipeline.md)). Hence the mood of the quarter and its rules are taken, and the form and numbers of a particular building are taken from its measurement. The general style of its content (pattern, wear, prompts) - in [style-book](content-style.md), the previous failures - in [list of rejected defaults](remaster-defaults.md).

## How to use it

- **Plan sheet** (`intent.md`, stage 1 pipeline). The "Quarter Rules section" lists the rules from here by numbers, such as `П1`, and does not retell them in their own words.
- **Concept** (`concept.md`,  2 step) refers to the quarter and the general material to which the texture relates.
- **The rule only applies in its own area.** Each rule has a name for construction and textures. The texture common to several quarters is unchanged by the rules of one quarter (Section "General Materials").
- **Source of the rule.** "User" is his words. "Original" is read from the frames and census. "Claude, confirmed" is the interpretation of Claude, which the user confirmed. New rule with the source of "Claude" before the user confirmation – hypothesis: it is checked by the frames of the asset.
- **Numbers are limiters, not goals** ([default 10](remaster-defaults.md#method)).
- **You can add, the atmosphere - you can not change.** Details and improvements that are not in the original (volume, objects, traces of life, movement, light) are added without separate consent, if you preserve the mood of the quarter and its rules. User, 2026-10-24: "We can improve on different aspects of preserving the atmosphere. We can add various details and improvements freely". What and where — [world-plan](world-detail-plan.md).
- Footage below - original. They are watched by the performer and reviewer. The frames in the generator are not going; the texture of the original can be submitted (user decision 2026-10-23), such a resource is derived from the original.

## whole town

![Khorinis from above: roofs with a shale and shale, stone of the wall and embankment, shooting points](../reports/content/2026-10-khorinis-bible/map.png)

Map - top view of the geometry of the world: X to the right, Z up. Red Arrows - The frame cameras of this document. Numbers go in order of sections, and inside the frame sheet - from left to right and from top to bottom.

![The city from the lighthouse, from the wall by the barracks and from the hill behind the upper quarter](../reports/content/2026-10-khorinis-bible/city.jpg)

 1–3 footage: city from the wall by the barracks (big frame), from the lighthouse, from the hill behind the upper quarter.

**Place.** Khorinis is the only city on the island and its port. It lies in a bowl between the cliffs above the bay and descends to the water by terraces. Heights - medians of the points of the quarter's path, from the level of the port:

| terrace | Over the port |
|---|---|
| lighthouse | ≈ 45 m |
| foot of the lighthouse, on a rock outside the city | ≈ 25 m |
| upper-quarter | ≈ 10,7 m |
| barracks | ≈ 9 m |
| downtown | ≈ 4,2 m |
| temple-platform | ≈ 2,8 m |
| port seafront | 0 |
| sewage | ≈ −4,9 m |

A wall with towers circles the city overland from the cliffs above the port to the cliffs behind the upper quarter. Two gates lead outside: the main one is to Lobart’s farm and deep into the island, the rear one is to the lighthouse and into the forest. The inner wall with gate separates the upper quarter.

**Spirit.** Poor port city of a colony on the edge of a kingdom, late Middle Ages. In the city there are paladins of the king, at the gates there are guards, trade is scarce. Everything is old, made by hands and many times repaired: the dampness of the sea, the smoke of hearths, the dirt under the feet. Not a postcard medieval or a glossy fantasy.

**The materials ladder.** Who lives where, you can see the materials: the higher the terrace, the more stone and the less naked wood.

| Quarter | Walls | Roofs | Underfoot |
|---|---|---|---|
| poor-town | board | horn | ground |
| port | boards below, half-timbered at the top; water-stone | horn | slab-stone |
| lower-town | half-timbered stone-pitch | shingle slate roughly | rag-stone |
| upper-quarter | stone bottom, half-timbered with cold white plaster, almost black wood, red and white diamonds | slate | flat-paving |
| barracks, wall, gate | stone | slate | pavers and earth |

The map shows this directly: the `ROOF_01` shale lies on the port and parts of the lower city, the `ROOF_04` shale on the barracks, the upper quarter, the wall towers and other parts of the lower city. In the lower city they are approximately equal 1 200 m² shingle 1 100 slate.

**Light.** Footage taken at noon. The sky is deep blue, the sun is hard, the shadows are thick and dark. Open embankment, market and square by the fountain. The narrow streets of the upper quarter, the barracks yard, the alleys of the poor quarter and the temple square at noon are almost entirely in the shadows. The materials themselves are dark: plaster is medium-gray with a warm or cold tint, the wood is dark, the roof and the earth are darkest. At night - oil lamps on poles, torches at the gate, warm light from the doors of taverns.

### Texture, geometry, model: who says what

The original has three layers, and each one says his own. We're replacing it in the same layer.

| Layer | What's on the phone | Example |
|---|---|---|
| Geometry | silhouette, floors, removal of the upper floor, curvature, heavy beams and racks, roofs | harbour-silden; oak racks 40 × 40 cm |
| Texture | material and age: boards, plaster, stone, moss, dampness, dirt; foot-stitch; sleeve | blackboard; tinker doorway `HAFEN_HOLZWAND_02` |
| Model | details that are considered close and that tell about the inhabitants: windows, doors, signs, lights, grilles, utensils, cargo | large lead window `NW_CITY_WINDOW_WOOD_OUT_01` in front of the hut wall; barrels, crates, nets |

The tree is not a single tree that is painted ([style-bible](content-style.md#building-before-texture)). What is drawn and what is worth the model, the frame is not guessed: see the preview of textures and the census of models next to ([default 5a](remaster-defaults.md#shape-and-main-feature)).

## Quarters

### Port and Poor Quarter

![Port: review from the tap, promenade, tavern, huts of a poor quarter](../reports/content/2026-10-khorinis-bible/harbour.jpg)

 4–7 footage: port on top of the crane, embankment by warehouses, port tavern, poor quarter hut.

**Place.** Downtown, by the water. The waterfront stands on a retaining wall. Its wall is `HAFENKAI_MAUER_01`, the largest surface of the city, 17 492 m². Along the embankment - warehouses, shipyard, tavern, brothel. Long pier goes to the ship of the Paladins. Behind the waterfront, under the city wall, is a poor quarter: a small bunch of boardwalk huts on earthen alleys.

**Who lives.** Fishermen, porters, sailors, poor, petty thieves. Kabatchik, brothel owner, loan shark, ship, blacksmith of a poor quarter. Paladins guard the ship. Under the port, in the sewer, the guild of thieves.

**Mood.** On one side open sky and water, on the other - the backyard of the city. Everything raw, tarred, smells like fish. Port is a place of work, not a show: the cargo lies directly on the stones. Poverty without Desolation: Here Live.

**Buildings and what they say.**
- **The waterfront houses** — tavern, brothel, warehouses (census blocks B032, B034, B035). Bottom - vertical boards `HAFEN_HOLZWAND_01`, top - half-timbered `WALL_03` with a takeaway above the bottom, high roofs with a honk `ROOF_01`. They say that money passes here, but it does not seem to be spent. Built hard, but long ago and cheap.
- **Poor neighborhood huts** (B031, B035–B037). One floor, all of the boards, the skate has sunk, the cornice is uneven ([plan-sheet](../reports/content/remaster/harbour-hut/intent.md)). In a poor wall - an unexpectedly elegant large window with lead binding (model) next to a small dark opening without glass (texture). They say, I’m a poor man, but I’m not a poor man.
- **Promenade.** Retaining wall of rough masonry with a horizontal ledge, large uneven slabs, curb with moss. Wooden moorings on iron bandages, wooden cranes.

**Materials and how they age.**
- Olive-grey boards. The front sides are whitened by the sun and salt, the cracks are darker, the bottom is darker and wet, moss in crevices and overflows.
- Gont gray-brown with olive, in moss. Dranks fall out, holes are visible on the stingrays: the roof is patched, but not changed.
- Stone embankment gray-brown with olive. The seams are dark and wet, the top of the plates is worn out with feet.
- Iron is small: rare forged stripes, rusty streams.
- Alleys are trampled dark earth, at the edges grass and garbage.

**Light.** The most open place in the city: during the day the embankment is lighter than all, but the walls of the houses remain dark. Poor neighborhood most of the day in the shadow of the wall. At night, there are lamps on the pillars along the embankment and light from the doors of the tavern.

**Objects.** Barrels, crates, nets, ropes, bags, cannons on the embankment, cranes. They are dumped as if by the walls and on the stones. They say they ship and fish here. Boxes - coarse pine, olive from dampness, without iron corners; the entire port has one or two forged lanes ([port-box](../reports/content/2026-10-crates-redesign/README.md)).

### Lower town and market

![Lower town on top, market square, house by the market](../reports/content/2026-10-khorinis-bible/lower-town.jpg)

 8–10 footage: lower city from above (big frame), market square under a canopy counter, house near the market from below.

**Place.** Middle terrace, 4 m above the embankment. The main street descends from the main gate to the port. Market - at the other end of the lower city, at the back gate. On the border with the upper quarter - temple square.

**Who lives.** Craftsmen and traders: blacksmith, archer, alchemist, shopkeepers, traders with counters in the market. Hotel, tavern. Militias walk the streets.

**Mood.** Close and busy, but calmer port. Commercial, but not rich city: houses well-groomed, but battered with damp.

**Buildings and what they say.** Two- and three-storey half-timbered houses: below is a stone basement and a shop (`FACHWERKBASEMENT_*`), above residential floors in an oak frame with warm dirty white plaster (`WALL_03`). Windows are small closed shutters in their frames (`WINDOW_03`), rhythm "window, wall, window". The top floor is made on consoles above the street, the roofs are high. Signage on brackets. They say that a house is a workshop or a shop with housing above it ([plan-sheet](../reports/content/remaster/market-house/intent.md)).

**Materials and how they age.**
- Plaster dirty cream, in olive spots of dampness. Lighter in the middle of the field, dirtier at the beams and below. There is no pattern of Krakelyur or lichen ([default 6](remaster-defaults.md#material-and-surface)).
- The oak frame is dark, olive-brown, with cracks along the fiber.
- The base is a buttercup stone with dark seams, greenish at the bottom.
- Market Square - old uneven `NW_MISC_OLDSTONEPATH_01` pavers with moss and grass in the seams.

**Light.** Market area open. Streets of medium width, under the removal of the upper floors of a thick shadow. At night – lights, lights from the tavern and hotel.

**Objects.** Receipts under sagging sheds of ochre fabric. The product gives small colored spots: greens, fabrics, pots. Gun barrels, signage, carts, carpets at merchants. This is the only place in the city where bright is appropriate, and then small spots on the goods and fabric.

### Temple Square

![The Temple of Adanos from below and the square from above](../reports/content/2026-10-khorinis-bible/temple.jpg)

 11–12: Temple of Adanos at the bottom of the steps and the square at the top.

**Place.** Between the Lower Town and the Upper Quarter. The square lies just below the market and is surrounded by high retaining walls of brown stone, above which are the houses of the upper quarter.

**Who knows.** The Temple of Adanos, he preaches a water magician. The poor and the townspeople come here.

**Mood.** Quiet well in the middle of the city, cool and shady, on the walls of the ivy.

**Buildings and what they say.** Open rotunda on an octagonal step base, dome, columns with carved belts, steps ledges. It is the only building inside the wall, made in another architectural language: light stone, dome, carving instead of half-timbered. He says the temple is older and more foreign than the houses around it.

**Materials.** Light yellow-gray stone with greenish streams. Ivy on the plaza walls (`IVY_*`). The floor inside is `SHRINEFLOOR_01`, shared with the monastery sanctuary and the magician's cave. The temple itself is a model, its textures are not among the 78 urban.

**Light.** During the day, the area is mostly in the shadow of the walls. The bright temple stands out against a dark background.

### Upper quarter

![Upper quarter from above, square with fountain, street, judge's house](../reports/content/2026-10-khorinis-bible/upper-quarter.jpg)

 13–16 footage: top quarter on top, square with fountain, street, judge's house.

**Place.** The highest terrace, about 11 m above the port, behind the inner wall. Entrance - by stairs through the gate between the two towers. Square with a fountain and a statue of a warrior in armor, town hall, the house of the judge, the houses of rich merchants, gardens behind the wrought-iron bars.

**Who lives.** The governor, the judge, the rich merchants, the alchemist. Lord Hagen and the Paladins sit in the Town Hall. Ordinary citizens at the gates wrapped guards.

**Mood.** Order, prosperity, closure. Streets are narrow high gorges, in the shade during the day; the square near the fountain is bright and spacious. Purely by the standards of Khorinis, but it is the same old town of the colony: plaster in spots, lichen on slate, moss in the seams of paving stones.

**Buildings and what they say.**
- First floor is stone, made of hewn blocks; lead-bound windows in stone frames.
- Above two to three floors of half-timbered with cold white plaster (`RICH_WALL_*`) and almost black wood (`RICH_BLACKWOOD_01`).
- Under the windows - fields with red and white diamonds (`RICH_WINDOW_01`). This is the main sign of the quarter: it is also carried by bay windows on the towers of the gate of the upper quarter.
- High slate roofs `ROOF_04` with lucarnae, corner bay windows-towers.

They say money and power, but power of the colony, not of the capital. Rich by island standards.

**Materials and how they age.**
- Plaster is colder and whiter than in the lower city, but the frame is dirty.
- The frame is darker, almost black.
- The stone of the base is gray-brown, seams are dark, sometimes moss.
- The slate is gray, small scales, in dark spots of lichen.
- Bridge `PFLASTERSTEIN_01` is smoother than the market, laid in circles around the fountain, moss in the seams.

**Light.** The square is lit, the streets between tall houses in deep shadow even at noon. At night, lights on pillars, lights in windows.

**Objects.** Fountain with statue, wrought-iron grates of gardens, flower beds, ivy, flags with coat of arms on towers. There is not enough rubbish: barrels and boxes are standing at the walls, not in the square.

### barracks

![Barracks from above, courtyard, building, weapons](../reports/content/2026-10-khorinis-bible/barracks.jpg)

 17–20: barracks from above, courtyard, building, gallery at the weapons station.

**Place.** Leg over the port at the city wall, about 9 m above the embankment.

**Who lives.** The militia under the command of Lord Andre: recruits, combat teacher, gunner. There are jail cells.

**Mood.** A fortress inside the city. Closed dark courtyard-well, heavy galleries, everything practical and without decorations. Strictness and fatigue.

**Buildings and what they say.** Huge slate roof quadrilateral around the courtyard, above it one half-timbered mezzanine with shutters - the same `WINDOW_03` module that the houses of the market. Walls of small hewn blocks of brown stone. Open galleries on oak racks with heavy runs. The yard is paved, the edges are trampled with earth. They say service, not housing.

**Materials and how they age.** Brown stone with dark seams, moss by the ground. The oak stands dark and grated. Lichen slate.

**Light.** The darkest open place in the city at noon. High walls and overhangs leave one strip of sun in the yard. In the galleries it is almost dark, in the openings - the warm light of the rooms.

**Objects.** Chests, bags, gun racks, crates. Just what the service needs.

### City wall and gate

![The gate of the upper quarter, the main gate outside and inside, the rear gate outside and inside](../reports/content/2026-10-khorinis-bible/wall-gates.jpg)

 21–25: upper block gate with stairs (big frame), main gate outside and inside, rear gate outside and inside. The wall outside - frame 3.

**Place.** The wall bypasses the city over land. It has round and square towers with slate tents. The main gate stands on the road to Lobart Farm and inland. The back leads to the lighthouse and into the forest, in front of them a moat. The inner gate of the upper quarter stands at the top of the stairs with stone flower beds.

**Whoa.** Every gate has a militia guard ([gateway](gates.md)).

**Mood.** Border: Outside the forest and wildness, inside the order. The wall is old, heavy, dark, it is not decorated.

**Buildings and what they say.** Clutching of hewn brown-gray blocks `NW_MISC_STRONG_STONEWALL_*`: canvas, corner stones, belts, arches and profiles. Teeth, loopholes, arched openings. The towers of the gate of the upper quarter are crowned with half-timbered bay windows with red and white rhombuses: behind them begins the upper quarter. They say the city holds the defense and does not let everyone in.

**Materials and how they age.** Warm gray-brown stone. The top of the blocks is lighter and erased, the seams are mud and moss, the dampness and moss are stronger at the bottom.

**Light.** Outside, the wall in the shade of trees during the day and itself gives shade. The Gateway is a dark dip in which the street glows. At night, torches at the gate.

### Lighthouse

![Lighthouse over the sea and at the foot](../reports/content/2026-10-khorinis-bible/lighthouse.jpg)

 26–27: Lighthouse over the sea and at the foot. View from the lighthouse to the city - frame 2.

**Place.** Behind the back gate, up the forest road, on the rock above the sea, outside the wall. Foot at 25 m above the port, fire at 45 m: it can be seen from the entire port.

**Whoa.** The old warden now lives in the port. The tower is run by bandits.

**Mood.** Lonely high tower above the sea, pine trees, wind. Old port guard.

**Buildings and what they say.** A square, slightly tapering upward tower of dark hewn stone, the same as the city wall. Narrow windows-slits. Upstairs open lantern on wooden racks (`WOOD_01`) with brazier (`HARBOUR_CANON_01`) under a red tent roof; this roof is not 78 urban textures. At the foot of the annex of the same boards as the port huts (`HAFEN_HOLZWAND_01/02`, `HAFEN_GIEBEL_01`), under the hinge `ROOF_01`. They say: lighthouse - part of the port, brought to the rock. Stone from the city, boards from the port.

**Materials and how they age.** Like the wall and the port huts. The sea dampness is the same as in the port.

**Light.** Open rock: daylight, tower dark against the sky. At night, the lantern fire.

## Rules of the quarters

Its texture of the quarter is the one that has more than half the area in this quarter, and in other quarters of the city does not go more than 15% and only in places of the same nature for (the port - a lighthouse and sewerage under it). Dole, in [table](../reports/content/2026-10-khorinis-bible/texture-districts.csv). Common Textures and Rules for Them in the Next Section.

### whole town

| № | Rule | Buildings and textures | Source |
|---|---|---|---|
| G1 | Palette dark and warm, saturation low. Bright colors - only small spots on fabric, paint and product | building-up; all 78 textures [city-table](../data/content/city-materials.csv) | original, [style-bible](content-style.md#palette) |
| G2 | Everything is old, handmade and repaired. Nothing new or flat | everything | original, [style-bible](content-style.md#wearing) |
| G3 | Darkness is part of the plan. The medium tone of the material is the purpose of the original, it is not lightened for the sake of detail | everything | original, [default](remaster-defaults.md#expected-from-other-remakes-but-not-yet-observed) |
| G4 | The materials ladder holds up.  `ROOF_01` is hard and poor, `ROOF_04` is rich and stone. The warm plaster of the lower city (`WALL_03`) is different from the cold upper city (`RICH_WALL_*`) | `city-roofs`, `market-house`, `upper-house` | Claude, user-confirmed 2026-10-21 |

### Port and Poor Quarter

| № | Rule | Buildings and textures | Source |
|---|---|---|---|
| P1 | Constant dampness. Moss and green plaque in the crevices, on the edges and in the shadow of the overflows. The tree is greenish, the ends are dark, the bottom is wet, rusty streams. Moss is no less than in the original | all the buildings of the port, the poor quarter and the annex of the lighthouse. Your textures: `HAFEN_HOLZWAND_01`, `_02`, `HAFEN_GIEBEL_01`, `WOODBEAM_01` (`harbour-hut`); `HAFENKAI_MAUER_01`, `HAFENKAI_BODEN_01`, `HAFENKAI_BODEN_TRANS_01` (its 19% table refers to the barracks at the point of the way, but they lie at the level of the port, at the ascent to the barracks), `HAFENRANDSTEIN_01`, `HARBOUR_WOOD_IRON_01` (`harbour-quay`); `DIRTYGROUND_WEG_02`, `_03`, `_END_01` (`streets`); `BODENDIELEN_DRECK_01` (`interiors`); `WOODBEAM_03` (`city-timber`, ship); `ROPE_01`, `HARBOUR_ROPEWALL_01` (`harbour-rigging`); portage | user: The "concept of the port quarter is that it is constantly damp, moisture, and this should affect all the buildings that are there" |
| P2 | Self-construction curvature. The horse has sunk, the eaves are uneven, boards, frames and shutters are uneven. Do not straighten with geometry or texture | huts of poor quarter B031, B035–B037, lighthouse annex; texture `harbour-hut` | user: If we "put a lot of these houses flat, then the feeling of a poor neighborhood will disappear" |
| P3 | Poor wall, fancy window. Large lead window - model `NW_CITY_WINDOW_WOOD_OUT_01`, in the texture of `HAFEN_HOLZWAND_02` - a small dark opening without glass. The main detail is not to reduce or simplify | cabin poor-town; `HAFEN_HOLZWAND_02`, window-piece | user, [ 1 defaults and 5a](remaster-defaults.md#shape-and-main-feature) |
| P4 | Port - open-air warehouse. The load is dumped unevenly, the tree is rough, without paint and inscriptions, iron is not enough | portables (stage 2), `harbour-rigging` | user: "boxes of Counter-Strike" ([default 4](remaster-defaults.md#shape-and-main-feature)) |

### Lower town and market

| № | Rule | Buildings and textures | Source |
|---|---|---|---|
| NN1 | Fakhwerk: dark oak frame on warm dirty white plaster, stone base. Rhythm "window, wall, window". Windows - small closed shutters in the upper middle of the field. The port dampness rule does not apply here | lower city and market houses (B048, B052, B053 and neighbouring ones). Your textures: `WALL_04`, `WALL_05`, `FACHWERKBASEMENT_CHAIN_01`, `_WINDOW_01`. General: `WALL_03`, `WINDOW_03`, `FACHWERKBASEMENT_EMPTY_01` | original, [plan-sheet](../reports/content/remaster/market-house/intent.md) |
| NN2 | The market is paved with an old uneven paver with moss and grass in the seams. Bright - only goods and fabric of canopies | market-place; `NW_MISC_OLDSTONEPATH_01`, `_WAY_01`; counters, sheds, merchandise | original |

Plaster of the lower city dirty, as in the original: whitewashing spots on top of olive soil, mold under the rigs, streams. Clean white walls are a sign of the upper quarter (B1)It distinguishes it from the lower city. User, 2026-10-23: "White walls near houses in the upper quarter, it kind of distinguishes part of the city". Previous retreat from `market-house` (whitewashing cleaner, 2026-10-21) is cancelled.

### Temple Square

| № | Rule | Buildings and textures | Source |
|---|---|---|---|
| X1 | The temple is another architectural language: light stone, dome, columns, carvings. It is lighter than the dark walls of the square, not vice versa | temple (model, stage 2), walls of the square; `SHRINEFLOOR_01` monastery-bound | Claude, user-confirmed 2026-10-21 |

### Upper quarter

| № | Rule | Buildings and textures | Source |
|---|---|---|---|
| V1 | The stone below, the white half-timbered with almost black wood and red-and-white diamonds above, the slate on top. Colder and cleaner than the lower city, but not new and glossy | upper Quarter, Town Hall, Judge's House. Your textures: `RICH_WALL_HALF_01`, `RICH_WINDOW_01`, `RICH_BLACKWOOD_01`, `INSIDEWALL_11`, `_12`, `_13`. `RICH_WALL_01` — 71% square; `RICH_WINDOW_01` and `RICH_BLACKWOOD_01` - a quarter in the same place.  `upper-house` design sheet takes down Onar's house | Claude, user-confirmed 2026-10-21 |
| V2 | The streets are paved evenly, with circles around the fountain; moss | streets and squares of the upper quarter, barracks courtyard; `PFLASTERSTEIN_01`, `PFLASTERSTEIN_BORDER_01` (73% and 54%, 26% barracks and 46%) | original |

### Barracks, wall, gate, lighthouse

| № | Rule | Buildings and textures | Source |
|---|---|---|---|
| K1 | Barracks - fortress: stone, slate, dark courtyard, no jewelry | barracks. There are no textures of its own, the closest `BROKENSTONE_01` (66% barracks, port 27%). The rest is common: `ROOF_04`, `WINDOW_03`, `PFLASTERSTEIN_*` | Claude, user-confirmed 2026-10-21 |
| S1 | One stone for the entire defense of the city: hewn brown-gray blocks, the top is erased, the dampness and moss below | wall, towers, gates, inner wall of the upper quarter, stone basements of the town hall and the judge's house, lighthouse tower; `NW_MISC_STRONG_STONEWALL_01`, `_SIDE_01`, `_ENTRANCE_01`, `_BLOCKBORDER_01`, `_ROUNDBORDER_01` (`city-wall`) | original, [city-file](../data/content/city-materials.csv) |
| M1 | Lighthouse - stone of the wall and boards of the port. He does not have his own textures in the queue: he shoots the assets `city-wall` and `harbour-hut` as one of their places | lighthouse | original |

## General materials

Common material – texture that stands in several blocks or even outside the city. This is a separate [line](remaster-pipeline.md#rework-queue) asset, not part of the building.

**Rule O1.** The general material is made according to the original plan for all its places at once. The one-quarter rule does not move it: moss is no less and no more than the original. His design sheet captures at least one location of each species, including locations outside the city. We do not make our own, more raw textures for the port on the spot common: the roof, beam and half-timbered remain unified for the port and the lower city, as in the original (user, 2026-10-21: leave "the roof, beam and half-timbered roof").

The share of the area by quarters - from [table](../reports/content/2026-10-khorinis-bible/texture-districts.csv); " out-of-town.

| Materials | Textures | Where is it | What's transmitting |
|---|---|---|---|
| Roofing with a hound | `ROOF_01` |  62% port, lower city 31%, outside 6%; huts, embankment houses, part of the lower city, lighthouse annex | tree, poverty, repair: moss, fallen dankas |
| Roofing with slate | `ROOF_04` |  37% upper quarter, 24% barracks, lower town 12%, outside 24% (Onar House, Orlan Tavern, hut by the mine); wall-towers | stone, wealth, power: gray scales, lichen |
| The underside of the roof | `ROOF_INSIDE_01` |  35% port, lower town 15%, outside 48% (Kitchen and stables Onara, tavern, farms) | dust and soot |
| Heavy beam | `WOODBEAM_02` |  63% port, lower town 24%, outside 12% (Orlan's Tavern, guard booth at Passage) | squirt-shaped olive-brown oak, cracks along the fibre |
| The ship's tree | `WOODBEAM_03` | port 100%, the Paladin ship | dark-red strapped |
| Boards and slats | `WOOD_01`, `WOOD_ORNAMENT_01`, `_02` | `WOOD_01` — outside 81%, in the city gate and lighthouse lantern; `WOOD_ORNAMENT_02` — outside 48%, the rest in all quarters | cock-burrow |
| Lower-town half-timber | `WALL_03`, `WINDOW_03`, `FACHWERKBASEMENT_EMPTY_01` | `WALL_03`:  43% Lower Town, 26% Port (tavern, brothel), 9% Barracks, outside 22% (Orlan Tavern); `WINDOW_03`: lower town 39%, 34% barracks (mezzanine), port 12%; `FACHWERKBASEMENT_EMPTY_01`: upper Quarter 57%, Lower Town 28% | warm plaster in an oak frame on a stone base |
| Bridge | `HAFENKAI_BODEN_01`; `NW_MISC_OLDSTONEPATH_01`, `_WAY_01`; `PFLASTERSTEIN_01`, `_BORDER_01`; `DIRTYGROUND_02` | plate-port; arch-stone; flat pavers - upper quarter and barracks; land - port 52%, lower city 17%, barracks 16% | underfoot the same staircase of materials as on the walls |
| Wall stone | `NW_MISC_STRONG_STONEWALL_*` | wall, towers, gates, basements of the upper quarter, lighthouse tower (`ROUNDBORDER_01` — 51% on the lighthouse) | city-defense |
| Ivy | `IVY_BORDER_01`, `IVY_FULL_01` | upper quarter near 50%, outside 35–48% (House of Onar), walls of the temple square | old age of stone, gardens of the rich |
| Interiors | `BODENDIELEN_*`, `INSIDEFLOOR_11`, `INSIDEWALL_*`, `DUNGEON*` | port and ship floors, walls of houses of the upper quarter, sewerage, monastery | — described in the work on `interiors` |

## Contrasts to preserve

- **The poverty of the port.** The huts are poor, crooked, raw, but inhabited: in the wall there is a elegant window, at the door utensils. Not to clean up or make a desolate.
- **Self-construction curvature.** A sown skate, an uneven cornice, different boards are a design, it is set by geometry. texture-free.
- **Darkness.** The city is dark in the shade day and night. Medium tone - the original's goals. Do not lighten or add light that was not.
- **Raw without desolation.** Moss and raid are from the sea, not from abandonment.
- **Trade, but not rich.** The lower town is well-groomed, but tattered.
- **Rich but old.** The upper quarter is cleaner, but not glossy: spots on plaster, lichen on slate.
- **Fortress, but inhabited.** Barracks are harsh, but they live in: bags, chests, light in the openings.

## What not to do

Compressed [default-list](remaster-defaults.md); the user’s reasons and words are there. Numbers match.

- **1.** Reduce and simplify the main detail of the building - at the port hut this window.
- **2.** Straighten and clean up the poor.
- **3.** Draw a window in the entire width of the field between the beams, the painted beams are thicker than the volumetric ones.
- **4.** Repeat the drawn frame with pure even geometry and add iron from yourself.
- **5.** Less moss and dampness than in the original.
- **5a.** Draw in texture what is a separate model in the original.
- **6.** Give the plaster pattern of Krakelyur or lichen.
- **7.** Make a tree imitate: too strong normal, canopy stove instead of sagging fabric.
- **8.** Paint a warm yard tree in gray clean.
- **9.** Put bright colored spots on large details.
- **10.** To bend numbers instead of a whole plan.
- **11.** Make textures one by one, without a common building.
- **12.** Take a paved common plaster instead of a module for a place.
- **13.** Change the scope and direction of the drawing against the original.

Expected by experience remakes: lighter and more saturated than the original, "clean and bright"; the light shows more than the original showed; "Typical Fantasy" instead of the local form.

## Sources and how to reassemble

- **View frames, 19 pieces:** `~/.local/share/gothic-ai/khorinis-survey/selected/`, cameras - `architecture-cameras.csv` in the same place. Original, Noon, Normal FOV Games, NPC and Effects Hidden.
- **Resurrection, 8 footage** (lighthouse, gate, temple)from above: [`khorinis-bible.bench`](../scripts/content/khorinis-bible.bench) script, shot on Ryzen via `gq`, shots in the video `~/.local/share/gothic-ai/khorinis-survey/captures/bible-02/original/`:
  ```sh
  QUALITY_PILOT_TASK=gothic-ai/remaster-khorinis-bible scripts/content/capture-quality-pilot.sh --prepare
  QUALITY_PILOT_TASK=gothic-ai/remaster-khorinis-bible scripts/content/capture-quality-pilot.sh \
    --capture original ~/.local/share/gothic-ai/khorinis-survey/captures/bible-02
  ```
- **Share of textures by quarter:** [`texture_districts.py`](../scripts/content/texture_districts.py) → [`texture-districts.csv`](../reports/content/2026-10-khorinis-bible/texture-districts.csv). Each section of texture is a quarter of the nearest point of the path; quarter of the point by her name. 71 texture `NW_CITY_`/`NW_HARBOUR_` it is considered worldwide (`intent.json` from `scripts/content-textures.sh --intent`). Seven `NW_MISC_` – within the city census limits only (`triangles.json` from `world-textures.cpp --triangles`): Wall and gate lobes are rough because the wall borders all neighborhoods.
  ```sh
  uv run --no-project --with numpy python scripts/content/texture_districts.py \
    --intent ~/.local/share/gothic-ai/texture-intent/intent.json \
    --triangles ~/.local/share/gothic-ai/harbour-house/triangles.json \
    --out reports/content/2026-10-khorinis-bible/texture-districts.csv
  ```
- **Map:** [`khorinis_map.py`](../scripts/content/khorinis_map.py); team docstring.
- Census of [`census.csv`](../reports/content/2026-10-harbour-house/census.csv), [city-file](../data/content/city-materials.csv), [design 71 texture](../reports/content/2026-10-city-intent/README.md) blocks, Asset design sheets `reports/content/remaster/*/intent.md`, [turn-up](remaster-pipeline.md#rework-queue).
- Terrace heights – medians of Y track points quarter from port median (−1,03 m world).

## User corrections log

User words are written literally. The rule from the amendment gets a number in its quarter, the rule "Claude" after confirmation changes the source.

**2026-10-21** — draft and frames of quarters shown to the user. Answers:
- the description of the quarters is correct: "Yes";
- rule-g4X1B1 q1, derived Claudeconfirmed: "Yes";
- common roof, beam and half-timbered remain the same for the port and the lower city, its raw textures for the port "will not". Written in rule O1.
