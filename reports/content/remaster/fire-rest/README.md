# The rest of the main world fire: lanterns, small lights, smoke

Continue rolling your fire after [fire](../campfire/README.md), [brazier](../brazier/README.md), [hearth](../hearth/README.md) and [candle](../candle/README.md).  17.11.2026"user's word: The rest of the fire". The models remain original; effects are taken from the torch and brazier, there are no new ones.

**Status on 17.11.2026.** Layer and lamp tree assembled (`fire-rest-2`), undergo engine checks, filmed on Mac next to the original. Clip steam sent to the user; the word "Yes, Enable" (17.11.2026) is included in the work content set `working-32`.  Ryzen not filmed.

## Inventory

| What | How many | Original | Now |
|---|---|---|---|
| Street lamp, MOB `FIREPLACE_NW_LAMP_01` | 43 |  `FIRETREE_LAMP` tree: a picture of a 40 × 60 cm flame and a lamp in 85 cm below it | his tree `vobtrees.d/FIRETREE_LAMP.json`: flames, tongues, sparks and haze of torch, lamp in the former place |
| Fire in the wall bowl `OC_LOB_TORCHHOLDER_FILLED` | 4 | `FIRE_MEDIUM` and `FIRE_SMOKE` | flames, tongues, sparks, smoke and haze of braziers |
| Fire on the ground `FIREPLACE_GROUND` | 3 | same | same |
| The Oroch fireplace `ORC_FIREPLACE_V3` | 2 | `FIRE_MEDIUM` | smokeless |
| vertel `BARBQ_NW_MISC_SHEEP_01` | 1 | `FIRE_MEDIUM` and `FIRE_SMOKE` | smoke-like |
| Other `FIRE_SMOKE` smoke: burnt pillars, remains, cold brazier | 35 | club | fire-smoke same place |

The engine did not have to change: he can use his firewood for MOB  2026-11-02 ([rule](../../../../docs/asset-migration.md)). Previous entry in the notes "lightlightlights need engine editing" was a mistake.

## Approach

`scripts/content/fire/rest_set.py`:
- **Lantern.**  MOB Nest – the middle of the original picture; wick on 20 cm below. Three flames of torch, tongues, sparks, marsh. Lamp - color of flame, flickering from flame, radius 550, on 85 cm under flame, as in the original.
- **Small lights.** Coal on 8 cm below the start of the original effect; they have. Smoke is only where it was in the original. The original lamp (1200 radius) gets the color of the flame and flicker and moves into the fire.
- **Smoke.** Each remaining `FIRE_SMOKE` is replaced by `OWN_BRAZIER_SMOKE`.

## Log

**17.11.2026, two-lap.**
1. The lamp of the lamp stood in flames, inside the cage: the bottom of the lamp obscured the pavement, the spot of light under the pole disappeared.
2. The lamp is back under the lantern, the spot on the pavement is back. Clip steam sent to the user.

Staff observation:
- With a 1200 radius lamp and flame color, the grass around the small lights is noticeably warmer and brighter than the (original it has a paler lamp color). Same thing happens at fires.
- The squirt of flame is not visible either in the original or in our country: the fire is closed with a hut of firewood. Only the lights have changed.

## Acceptance

According to the clip of the couple "the original | our" at night: a lantern on the square, a fire in the bowl, a fire on the ground on both sides, a hearth. The user's eye.

Unchecked: fire smoke (not filmed), lights outside the square, small lights during the day.

## Ryzen: view (17.11.2026)

According to the user, Yes, "check it out.". RTX 3080, Vulkan, trace GI; together [candle](../candle/README.md).

- **Cost.** `scripts/perf-content.sh working-30 working-32 xardas harbour-night market fires` (before candles and the rest of the fire → after), window 1728 × 1117, A B B A:

| Place | p50 A → B, ms | Δ p50 | p95 A → B, ms | Δ p95 | The verdict of the test bench |
|---|---|---|---|---|---|
| `xardas` (candles and chandeliers) | 7,63 → 7,62 | −0,2 % | 8,45 → 8,48 | +0,5 % | noiselessly |
| `harbour-night` (port-light) | 7,78 → 7,82 | +0,6 % | 9,23 → 9,45 | +2,5 % | doorstep |
| `market` (day-day) | 8,06 → 7,89 | −2,1 % | 9,49 → 9,22 | −2,9 % | at the threshold (quickly) |
| `fires` | 7,52 → 7,50 | −0,2 % | 8,72 → 8,72 | 0,0 % | noiselessly |

- **Type.** Pairs "up to | after" are shot in the same angles as on Mac, plus a flashlight during the day (`.bench/rest-ryzen/`). Candles, chandelier, lantern, fire in the bowl, fire on the ground and oracle fire new flame, no breakage of the frame. Light spot on the pavement in place. At the orc hearth the lamp is now in flames, and the bowl casts its shadow on the floor. Around small lights, grass and stone are noticeably oranger than the original. During the day, the flames of the lantern are barely visible in both sets.

## What remains original

- 2 wall torches, whose fire has daughter objects: their model comes together with a part of the torch, the reassembly of which requires the model to be baking.
- 5  `BSFIRE_OC` forges: fire part of MOB model, not disassembled.
- The other three worlds.

## How to reassemble

```sh
F="uv run --no-project --with numpy python scripts/content/fire/rest_set.py"
$F build --base ~/.cache/gothic-ai/base/<отпечаток>
$F pack --set fire-rest-3
```
