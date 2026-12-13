# Concept: Wall Torch: Model and Heat of the Head

Asset `wall-torch-model`. It is based on [plan-sheet](intent.md), [research](research.md) and the city's bible. Form, main detail and mood - from the plan sheet. Here is decided the execution: how it is built, from what, how it ages and how it sits on fire.

## What is this thing

Common torch of the island: resinous pine club inserted with a thick end up in a forged ring on a pin and set on fire. Rings forged by the city blacksmith by dozens, clubs are cut and changed by servants, novices and guards. There are no decorations, the thing is the same in the tower of the magician, in the temple and above the "door of the Red Lantern". Burns every night for years: iron in the scale and soot, black tree from soot and tar.

## Construction

| Part part | Construction | Size, cm | Volume or painted |
|---|---|---|---|
| Dubinka | resinous pine, hewn with an axe: round, with flat uneven edges, slightly curved; it tapers into the coll and it jams itself in the ring | length 80;  7 thickness at the com, 12 at the burning end | volumetric; fibre and chips - normal |
| Upper belt - ring holder | forged strip, lower edge cut by uneven teeth down; suture riveted | width 4, thickness 0,4; at 55 cm from comb | voluminous, thick teeth |
| Upper pin | square-rod, forged with a ring; end in the wall - a crutch driven into a timber or a masonry seam | cross-section 2,5; 30 club-to-wall | voluminous |
| Lower belt and short pin | the same jagged stripe on the coll: does not allow the tree to cut; from it to the wall - a short pin, holds the slope | width 3; pin 10 wall-to-wall | voluminous |
| Burning part | top-third; three options below | length 25 | voluminous; coal cracks - normals and heat mask |

 24° club tilt from vertical, burning end from wall: burning drops fall past wall and pin.

### Options for the burning part

Selects the user by concept.

- **And. Mole** — as in the original, without any derogation. The tree itself burns: the end is split with an axe four to six lobes to a depth of 12 cm, the shares slightly diverged. The upper third is charred in black cracked "crocodile skin", down to the belt of glass and frozen tar sludge. Heat in the split and in the cracks of coal.
- **B. Winding** — rejection: The original fabric does not have. The top third is wrapped in a coma of pacley and rags in resin, 14 × 22 cm, intercepted by three turns of wire; zip-belts don't let the winding slide. The heat is on the shattered edges and between the turns.
- **V. Basket** — retreat: Changes the main detail and adds iron. The upper belt grows into a basket of eight forged stripes 20 cm high, opened to 16 cm, with a hoop at the top. Inside, tar chips and peels burn. Heat - layer of coal behind the stripes.

## Materials and weathering

- **Pine.** Almost black-brown from soot, tar and hands: in the frame of the original `#191614`, worn seats `#27221D`. The com has a dark greasy gloss from the hands, on the edges of the chipped. The burning part darkens to coal-black. Moss and dampness are not: the thing is dry and common to all places.
- **Wrought iron.** Dark gray-brown `#3A352C`, matte, with hammer marks; in the deepest rust, the edges are erased to a dull gray `#7C6A55`. The fire has scallop and soot. No sparkle.
- **Coal of the burning part.** Black, matte, cracked; corneal. Smoldering places in the albedo are black: the color gives them glow, otherwise the lamp paints the heat with orange paint.

Colors taken from the original at noon, these are limiters. We ask for the concept dark, on a dark gray background ([default 9f](../../../../docs/remaster-defaults.md)).

## Textures

| Texture | What it's portraying | Layout | Positional features |
|---|---|---|---|
| `OWN_WALL_TORCH_01`, 1024² | atlas of the object: baton, iron, burning part | scattering in parts, fibre along the baton; about 10 texks per centimeter | squirting thicker to the burning end, gloss at the com, scalp at the ring |
| normal | axe edges, fibre, coal cracks, hammer marks | same | — |
| ORM | shading, roughness (dry above 0,8), metal; alpha-mask | same | heat-only |

 `OWN_WALL_TORCH_01` material in `materials.json` with `"emissive"`; the original `MOMEBRAZIER` and `OBJ_CITY_STREETLAMP_01` are not touched – they are braziers and lights.

## Flame on the head

Now the card of the flame is on the end, like a candle, and the heat is drawn. Po Po Po [study](research.md#standard-a-real-torch):

1. **The head is the dark core at the base of the flame.** The base of `OWN_TORCH_FLAME` cards falls on the sides of the burning part. In front of the head, soft particles thin the flame themselves, and it is visible through it.
2. **Tongues on the head.** New emitter: small cards of the same atlas, 8–12 cm, are born on the surface of the head, rise to 10–20 cm for 0,25–0,4 cm. They close the joint and give the flames from the sides.
3. **Heat.** Mask in the cracks and on the edges of the charred part, `"emissive"` engine: dull red on the edges, orange in the depth. Breathe slowly (`emberBreath`); if on the head it is read inanimate - refinement of the engine heat "in the beat of flame".
4. **Pulse.** `flicker` 4,5 Hz instead of 6: Head thicker.
5. **Light, sparks, drops, soot** re-enter the new head; lamp illuminates the club and belt.

## Concept

Three variants, 14.11.2026, two frames of `image_gen`: the thing during the day and it is burning at night on (the wall edit the first frame). The user chose option B: "B. Winding".

![The fire part: on top of the thing, below it at night](concepts.jpg)

Sources - `content-sources/wall-torch-model/concept-attempt-1…6.png` with prompts in JSON next to B – 1 and 2, B – 3 and 4, A – 5 and 6. The first formulation of variant A did not pass the filter of the image generator; c the repeated "split with an axe into shares" is replaced by "split into chips, like the end of a crushed log".

My reading is [preserve-list](intent.md#preservation-checklist):

| Item | And. Mole | B. Winding | V. Basket |
|---|---|---|---|
| 1. Thick club, expanding to fire | yes | yes | yes |
| 2. Slope 24° ± 5° | 25° | 23° | 21° |
| 3. Belt on 0,69 length | 0,47 | 0,45 | 0,43 |
| 3a, 3b. Teeth, belt on the collapsible | yes | yes | yes |
| 4. Two pins: at the belt and at the com | one: no com | one: no com | one: no com |
| 5. Carbonated top | yes | yes | yes |
| 5a. The tree itself is burning | yes | no: winding | no: basket |
| 6. Tone of club | lighter than the original | lighter | lighter |

What's not a concept:
- **Belt position.** All three belts are about the middle, and the burning part occupies 40 % of the length. In the model belt - on 0,69, the burning part - the upper third: in a dispute between the concept and the measurement wins the measurement.
- **Tone.** The tree on the concept is brown, the original is almost black (`#191614`). The tone sets the atlas by measurement ([default 9f](../../../../docs/remaster-defaults.md)).
- **Second pin.** On the concepts of the support one: the design sheet before 14.11.2026 called one, the second pin at the kom was in the measurement. The model has two pins, like the original.
- **The bump on the wall.** In the day's footage, this is a piece of timber to show the crutch; in the night shots A and B, the generator left it on the wall. It does not enter the model: the pin goes into what is behind the torch.

### Types of winding sheet and reviewer

List of types of the selected variant (side, front, top) - `concept-attempt-8.png`: editing the frame of the variant B with a belt on two-thirds of the length, a darker tree and a second, short pin at the koml (`concept-attempt-7.png` - the same sheet without it).

Reviewer R1 (`reviews/r1-wrap`, standard - three frames of the original) the sheet rejected:

| Item | Answer | I saw what I saw |
|---|---|---|
| 1, 1a, 3, 3a, 3b, 4, 5, 5a | yes | baton, thickness ratio 2,2 (original 1,8, tolerance ±25 %), belt on 0,63, teeth, belt on the kom, two pins, charred winding |
| 2. Slope | no | 16,5–17° counter-sheet 24,4° |
| 6. Tone | no |  `#342c28` vs. `#1d1a15` tree, belt no lighter than tree |
| 7. Dimension | no |  40 cm versus 45 - a consequence of tilting |
| P4. Heat | no | leaf-torch doesn't burn |

Rejection is not taken from the picture: the model receives the slope and removal from the measurement of the original (24,4°, `lean_deg` assembly metric), the tone of wood and iron from the measurement of the textures of the original (atlas purpose), heat - with a glow mask. The sheet sets the nature of the winding, wire, lining and forging. Regenerate the sheet for the sake of the angle did not: the generator keeps the number of corners poorly, and the check of the shape is a pair in the game (R3).

What the concept sets for fire: in all three night shots, the flame begins on the sides of the burning part, it is visible by a dark core, the heat sits in the cracks. The height of the flame on the frames - 35–45 cm, above the calculated 25–33 cm; the flame of the game remains as calculated.
