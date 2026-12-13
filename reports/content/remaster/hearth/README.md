# The fire: its flames in the fireplaces of the city

The third step is to roll the flame of the torch onto the rest of the world fire, after [fire](../campfire/README.md) and [brazier](../brazier/README.md).  16.11.2026"user decisions: Let’s roll flame technology on all items in the"game, about models – "Only flame,"about step – Heads "and furnaces". Fireplace models remain original, fire, sparks, smoke and light change.

**Status on 16.11.2026.** The effects and layer of 55 lights in 46 main world fireplaces are collected, tested, and filmed on Mac next to the original (`hearth-3`). Included in the game’s work content by the `working-26` set by the user’s word "Yes, turn on" (16.11.2026) after the clip of pairs; there were no separate comments in the form.  Ryzen not filmed.

## Inventory

The remaining main world fire after torches, fires and roasts - 66 effects `FIRE` and `FIRE_MEDIUM`:

| What | Fires | Location |
|---|---|---|
| Fireplace `NW_CITY_FIREPLACE_NORMAL_01` | 21 | townhouse |
| Fireplace `NW_CITY_FIREPLACE_LARGE_01` | 17 | houses of the city, monastery, tower of Xardas |
| The fireplace in the wide `NW_CITY_FIREPLACE_LARGE_02` fireplace and `_021` | 17 | upper-quarter; in one fireplace up to five lights in a row |
| Torch holder `OC_LOB_TORCHHOLDER_FILLED` | 4 | street, outside this step |
| Fire on the ground `FIREPLACE_GROUND`, spinning, oracle | 6 | street, outside this step |
| Fire without fireplace nearby (21766) | 1 | under the floor of the house, the daughter to the fire hearth: goes with it |

Fireplaces in the world 56, fire in the 46. There are no separate models of furnaces with fire: `STOVE_NW_CITY_01` — MOB without its fire, the fire next to it stands in the fireplace.

 36 lights have their own `FIRE_SMOKE` smoke in the furnace and sound. Original light: lamp with radius 15 cm (color changes, room does not illuminate) and switched off static lamp. The room is not lit in the original.

## Goal

The fire in the furnace is read by burning firewood, not a yellow cloud: several languages of different heights that break off and go out, rare sparks, a thin stream of smoke goes under the hood, the room receives a warm shimmering light from the hearth.

## Reference

- **Fireplaces** (measurement of the mesh and)frames: floor plate on −150 cm (normal) and −182 cm (large) from the beginning of the model, furnace is open sideways −z. The opening of the frames is about 1,2–1,3 m high and from 1,1 m wide; a wide fireplace - about 2,5 m.
- **Original fire** fills the opening: about 0,6 × 1 m, blurred yellow cloud. In a wide fireplace, five of these lights merge into a wall.
- **Like life.** Fire in a residential hearth - half of the opening and below: above it, the flame licks the jumper and smokes into the room. Smoke goes into the chimney with thrust and is not visible in the room.

## Approach

`scripts/content/fire/hearth_set.py`, commons `campfire_set.py`:
- **Every fire of the original** replaced in its place: three flames of the torch atlas (64 × 99 cm and two 46 × 71 cm; the flame in the cell below,)the tongues, the sparks.
- **Smoke** — a thin stream of the same simulation, extinguishes half a meter above the flame, under the cap. The original club in the furnace is being cleaned.
- **Light.** Each fireplace has one lamp above the middle of its lights, shifted by 20 cm to the room: the color of the flame, flickering from the close fire, swinging 1 cm at 1,2 Hz, radius 5 m. The original lamps are not touched.
- **Layer.** Removed `FIRE` in fireplaces and their `FIRE_SMOKE`: 91 object. The sound stays.

## Log

**16.11.2026, three-lap.**
1. Flame 34 × 52 cm. Three times less than the original and lost in the furnace: the height of the opening was estimated by the tops of the mesh in 60–80 cm, and on the frames it is 1,2–1,3 m.
2. Flame 52 × 80 cm. It is read by fire in the hearth, in large fireplaces a little shallow.
3. Flame by number "Method". Clip steam sent to the user.

Footage and clips - on Mac (without tracing and GI).  Mac rooms are bright and night, so the contribution of the new lamp is almost invisible in these frames.

## Acceptance

According to the clips of the pair "original | ours" in four models of fireplaces: by the user’s eye. Fences: the flame is not higher than the bar of the opening and not wider than the furnace, the smoke does not come from under the cap into the room.

Unchecked: light of new lamp in dark room (Ryzen), price, smoke over roofs in the (original, the club from the furnace could pass through the cap and the roof outwards; now he's gone).

## Ryzen: view (17.11.2026)

Filmed on Ryzen traced and GI, price measured with fire and other fire: [numbers and conditions](../campfire/README.md#ryzen-view-17112026).

Light of the new lamp of the hearth: on the frames of the pair with the control set of the room at night are illuminated and without it, the lamp contribution is visible only by the light on the floor of the furnace. There was no dark room to check in the shooting.

## marev (17.11.2026)

The fireplace has its own mare `OWN_HEARTH_HAZE` furnace ( `hearth-4`): [method](../../../render-features/2026-11-16-heat-haze/README.md). Cut on Mac; included in the working content by the `working-30` set by the user's word "Yes, turn on" (17.11.2026).

## How to reassemble

```sh
H="uv run --no-project --with numpy python scripts/content/fire/hearth_set.py"
$H effects
$H layer --base ~/.cache/gothic-ai/base/<отпечаток>
$H pack --set hearth-4
```

The kit needs a torch atlas (`torch-model-*`) and some `smoke-*` smoke from the work kit.
