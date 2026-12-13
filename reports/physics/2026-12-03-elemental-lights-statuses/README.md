#  4.5 Stage: Dynamic Light of `ElementalField` Foci and Statuses NPC (`StatusEffectSystem`)

Development of 3–4 Stages from [`docs/physics-fx-architecture.md`](../../../docs/physics-fx-architecture.md).

## 1. Goal

1. **Dynamic lighting from burning fires (`ElementalField::collectFireLights` + `WorldView` + `LightGroup`):**
   - Active burning cells (`temp >= 0.35`) cluster on CPU in a pool up to **8** point fire sources (minimum step between `4,5 м`,  `+68 см` height above the ground, `380–860 см` range, multifrequency flickering of flames in the warm orange-amber spectrum).
   - Sources are recorded in a regular `LightGroup` with `volScale = 1.35`, so a night fire automatically illuminates walls, ground, NPC, `ClothGpu` cloaks, smoke/vapor (`PfxBucket::nearLights`) and volumetric fog (`VolumetricLights`).
   - With an empty field (`field.empty()`), all sources are released — **0 lamps and 0,000 ms CPU/GPU**.
2. **Built-in Elementary Statuses NPC and Hero (`StatusEffectSystem` in the Q-Editorial System `world_elemental.cpp`):**
   -  3 of embedded statuses are registered:
     - `elemental.burn` (`Fire | DoT | Debuff`, takes off `Frost | Wet`, `3 с`, tick `1 с`, `-6 HP/с`);
     - `elemental.chill` (`Frost | Slow | Debuff`, removes `Fire`, `3,5 с`, `0,68×` speed, endurance regen `0,70×`);
     - `elemental.wet` (`Wet`, removes `Fire`, `4 с`, speed `0,94×`).
   - At active field (`!field.empty()`) `World::tickElemental` only checks `player()` and `wobj.npcNearList()` within a radius of 48 m; on an empty field (all vanilla and `npc-day-parity`) the bypass is not started (`0 мкс`).
   - Statuses are automatically saved/downloaded via the standard `worlds/<WORLD>/status-effects` and visible to mods via the `SimEventBus`.

## 2. Acceptance procedure

1. **Contracts (`gothic-elemental-test`):**
   - Clustering of `ElementalField::collectFireLights` (0 at rest, 1 focus → 1 light at centroid 2 focus via 10 m → 2 light, ceiling 8 lights, reset by extinguishing/cleaning).
   - Complete `StatusEffectSystem` cycle for `elemental.burn` / `elemental.chill` / `elemental.wet` (ticking DoT, slowing down `0,68×`, removal of fire   ice/water, expiration of the timer).
2. **Live visual gameplay bench on Mac Metal (`NEWWORLD.ZEN`, midnight `23:00` at Khorinis Market Square):**
   - Footage of "to fire" in the dark (`fire_lights: 0`, `burning_npcs: 0`, `chilled_npcs: 0`).
   - Fire next to the hero at night (`elemental fire`): warm, flickering lighting of the walls, paving stones and the hero's cloak (`fire_lights >= 1`, `burning_npcs >= 1`).
   - Transition to the frost zone (`elemental frost`): removal of burns and imposition `elemental.chill` (`chilled_npcs >= 1`).
   - Clearing the field (`elemental clear`): `fire_lights == 0`.
3. **Integration:** `engine-platform-link`, `engine-rpg-link`, `scripts/check.py run`, `debt.py check`, `engine_layers.py check`, `scripts/island.sh`  Ryzen, `SCENARIO=load_rewind` on Mac, green CI `tests`.

## 3. Results of the audits (2026-12-03)

- `gothic-elemental-test`: **96 passed, 0 failed** (including clustering to 8 of `ElementalField::collectFireLights` lights, cleaning discharge and full cycle  `elemental.burn` / `elemental.chill` / `elemental.wet` statuses in `StatusEffectSystem` with DoT,  `0,68×` deceleration, mutual withdrawal and save/load round-trip).
- `engine-platform-link` (`25` ) `engine-rpg-link` (`26` objects) Engine layer guard (`504 platform / 319 RPG`): Pure.
- Live night bench in `NEWWORLD.ZEN` (`23:00`, Khorinis Market, Mac Metal `1280×720`, `.bench-out/elemental-lights-run1/`):
  - Fire: `active_cells = 0`, `fire_lights = 0`, `burning_npcs = 0`, `chilled_npcs = 0`, `tick_us = 0`, `phys_tick_us = 0`.
  - Fire (`elemental fire`): `active_cells = 93`, **`fire_lights = 3`** (warm flickering light counter, walls, paving stones, armor and paladin cloak), **`burning_npcs = 1`**, `chilled_npcs = 0`, `tick_us = 18`.
  - Freezing (`elemental frost`): `active_cells = 45`, **`fire_lights = 0`**, `burning_npcs = 0`, **`chilled_npcs = 1`** (removal of `elemental.burn`, icing of cloak and paving stones), `tick_us = 4`.
  - Cleanup (`elemental clear`): `active_cells = 0`, `fire_lights = 0`, `tick_us = 0`, `phys_tick_us = 0`.

![Khorinis Night Market to Fire - 0 Fire Lamps, Dark Counter and Cold Paladin Armour](01_night_before_fire.jpg)

![Fire at night – 3 dynamic twinkling fire source illuminates counter, walls, armor and cloak, superimposed elemental.burn](02_night_fire_lights.jpg)

![Frozen at night - light of fire removed, elemental.chill removed burn, paving stone and cloak covered with frost](03_night_frost_chill.jpg)
