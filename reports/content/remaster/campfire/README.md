# Fire: its flames on the original model

The first step of rolling the flame of the torch on the rest of the fire of the world.  16.11.2026"user decisions: Let’s roll flame technology on all items in the game" and the question of whether to change the models of fires, roasters and lights "– Only flames". The model of the fire remains original, fire, sparks, smoke and light change.

**Status on 16.11.2026.** The effects and the 45 layer of the ground-world fires are collected, tested, and filmed on Mac next to the original (`campfire-5`; the smoke from the simulation, its atlas - in part `smoke-1`). Included in the game’s work content by the `working-24` set by the user’s word "Yes, turn on" (16.11.2026). Clip of pairs sent to the user, there is no separate verdict in appearance.  Ryzen not removed: communication broke on the loading of the set.

## Census of fire

Fire of the Four Worlds on the Base (`vobs.json`), except for wall torches:

| Type | What's made in the original | NEWWORLD | ADDONWORLD | OLDWORLD | DRAGONISLAND |
|---|---|---|---|---|---|
| Wall torch not (replaced) | `FIRE_MEDIUM` on `OW_MISC_WALL_TORCH_01` | 2 | 169 | 21 | 81 |
| Fire | `FIRE_HOT` on `NW_MISC_FIREPLACE_01` | 45 | 22 | 7 | 8 |
| The roast | `FIRE_MEDIUM` on `OC_LOB_LIGHTER_HUGE3` | 42 | 19 | 2 (MOB) | — |
| Street lamp | MOB `FIREPLACE_NW_LAMP_01`, fire `FIRETREE_LAMP` | 43 | — | — | — |
| Fire of fires and stoves | `FIRE`, `FIRE_MEDIUM` lamp-light | near 60 | 3 | near 20 | — |
| The torch-holders, the bowls of the Old Camp | MOB tree-lined `FIRETREE_LARGE`, `FIRETREE_MEDIUM` | — | — | near 90 | 2 |
| Oroch lamps and fires | `FIRE`, `FIRE_MEDIUM` on `ORC_*` | — | — | 12 | 29 |

 MOB (`oCMobFire`) fire is created by the `FIRETREE_*` tree itself when MOB is lit (`fireplace.cpp`). The layer of objects it does not get: you need to edit the engine.

## Goal

The fire is read by living fire on wood, not by a pillar of sprites: several languages of different heights that break off and go out, sparks, thin smoke, warm light that flickers and walks slowly. The same fire as the torch is one family in color and movement.

## Reference

- **Model of the original** (measuring of)the mesh: a ring of stones about 1,8 m wide, ash on 4 cm above the center, a hut of logs up to 45 cm above the center, its foot width is about 0,9 m. Earth - about 45 cm under the center. The flame of the original - about 1,2 m.
- **Height of flame.** According to Heskestad's `L = 0,235·Q^0,4 − 1,02·D` formula, a fire with a width of 0,9 m gives an average height of about 0,7–1,1 m at 100–200 kW; the tips fly up to one and a half times higher. It's a formula score, not a meter.
- **Puffing.**  `1,5 / √D` frequency: at 0,9 m, about 1,6 Hz, almost three times slower than the torch head.
- **Type.** The flames are not continuous: the tongues between the deer, at the base are wider, higher tear. The sparks fly up and out beyond 1–2 s The smoke of dry wood is thin and grey.

## Approach

`scripts/content/fire/campfire_set.py`:
- **Six flames** from the torch atlas (`OWN_TORCH_FLAME.TGA`, SmallFlame01, [note](../wall-torch/flame-sim.md)): the average 80 × 124 cm two side by side on 62 × 96 cm, three between poles on 42 × 65 cm. Each plays at its own speed, 34–46 cells per second, so together they don't repeat. Tex at medium - about 6 mm.
- **Particle languages** the same atlas is born in a circle 40 cm, rise and fade.
- **Sparks** — torch-effect. **Smoke** — simulation, [smoke-note](../smoke/README.md); the first three laps had a smoke club of port huts.
- **Light.** Its fire lamp gets the color of the flame of the torch, flickering from a wide flame and swinging 2 cm at 1 Hz; it is 55 cm above the center. A fire without a lamp lamp is added.
- **marev** (16.11.2026, `campfire-7`; new smoke – `campfire-8`): Sprites without color over flames shift frame behind them, [note](../../../render-features/2026-11-16-heat-haze/README.md).
- **Layer.** At the fire, `FIRE_HOT`, `FIRE_SPARKS` and the original `FIRE_SMOKE` smoke are removed under `FIRE_HOT` - each with its own number: the layer, removing the object, leaves its daughters in place. One base fire without fire (24716) is not touched.

## Log

**16.11.2026, three-lap.**
1. Wide flame Flame03 (56 × 104 cm). The flames came out below the logs: in the Flame03 cell, the fire occupies a third of the height. If the fire was larger than a centimeter, the atlas would have been postponed.
2. All from the torch atlas, average flame 46 × 71 cm. Again not enough: the size of the fire was considered from the fire width 0,5 m, and the foot of the hut - 0,9 m, and the flame of the original about 1,2 m.
3. Fire increased by 1,75 times (number "Method"). In the frames of six types of flames in height close to the original, the languages are clearer, logs are visible through the fire. Smoke is reduced and rarefied: in the first round he went brown clubs.

Footage and clips - on Mac (without tracing and GI): `.bench/campfire/`.

**16.11.2026 — the smoke of the original was left behind.** User's comment on new smoke clips: There "are two smokes. At the same time, the new normal and the old shitty,"then a circled pole over the fire: You have "not yet removed a bad piece of smoke from the main hearth". Check: the fire was removed by a set without a single smoke - a column of brown clubs remained. The reason: the original `FIRE_SMOKE` is a daughter object of `FIRE_HOT`, and the layer, removing the object, raises its daughters in its place (`removeLayerVob`); I thought they were leaving with him. This was the case with 42 fires in all sets from `campfire-1` to `campfire-8`, including those included in the game. In `campfire-9`, the original smoke is removed by its own number (88 removals instead of the original smoke 46). Included in the working content by the `working-28` set by the user's word "Yes, turn on" (17.11.2026). Census of daughters at remote objects on all layers: torches, roasters and foci there is no such thing; the fires have one fire of the original under the floor of the house (21766), it does not move.

## Acceptance

The clips of the pair "original | ours" night and day, with 4 and 9 m: the eye of the user. Fences: the flame is not higher than 1 m above the ash, does not cover the logs with a solid stain, the price in the frame is in noise.

## Ryzen: view (17.11.2026)

According to the user, "Let's go to Ryzen and measure.". RTX 3080, Vulkan, tracing and GI included.

- **Type.** Fire, three braziers and three fireplaces removed by set `working-28` (1600 × 1200); fire and fireplaces - also a `fire-control-1` control set (the same set without the `campfire-9`, `brazier-4`, `hearth-3`). Flames, sparks, smoke and haze work, there is no breakage of the frame. Footage — `.bench/fire-ryzen/`.
- **Cost.** `scripts/perf-content.sh fire-control-1 working-28 fires harbour-night`,  1728 × 1117, A B B A:

| Place | p50 A → B, ms | Δ p50 | p95 A → B, ms | Δ p95 | The verdict of the test bench |
|---|---|---|---|---|---|
| `fires` (fire by night and day, roasting, wide fireplace) | 7,26 → 7,45 | +2,6 % | 8,33 → 8,66 | +4,0 % | doorstep |
| `harbour-night` (nightport) | 7,63 → 7,64 | +0,2 % | 9,17 → 9,20 | +0,3 % | noiselessly |

  By type (p50, one repeat A and two B): fire with marsh - within the repetition spread (±0,15 ms), brazier and fireplace with five lights - about +0,2 ms. Separate contribution of the passage of the hare on these species is not visible.

The smoke of the fire during the day on Ryzen is barely visible, as on the Mac; density not matched.

## How to reassemble

```sh
C="uv run --no-project --with numpy python scripts/content/fire/campfire_set.py"
$C effects
$C layer --base ~/.cache/gothic-ai/base/<отпечаток>
$C pack --set campfire-6
```

Set for shooting – `building_set.py compose campfire-view-6 <рабочий набор> campfire-6`: parts need a torch atlas and some `smoke-*` smoke from the working set.
