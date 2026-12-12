# Candle: its flame of candles and chandelier-pentagrams

Continuing to roll your fire ([fire](../campfire/README.md), [frill](../brazier/README.md), [hearth](../hearth/README.md)).  17.11.2026"user comment: We don’t seem to have all the fire sources switched to new ones. The candles in Xardos Tower are still old". The models remain original, only the flames change.

**Status on 17.11.2026.** Effects and a layer of 154 candles and 59 bowls collected (`candle-2`), tested layer, filmed on Mac in Xardas Tower next to the original. Clip steam sent to the user; the word "Yes, Enable" (17.11.2026) is included in the work content set `working-31`.  Ryzen not filmed.

## Inventory

| What | Fires | How it burns in the original |
|---|---|---|
| Candle `NW_CITY_CANDLE_01` (157 models, 3 without fire) | 154 | flat image `FIRE_COMPLETE_A0.TGA` 20 × 50 cm, 10 frames per second |
| Chandelier-pentagram `DT_LIGHTER_PENTAGRAMM` (12 models, 2 without fire) | 59 | same picture over each of the five bowls, with a glare `ZFLARE6` |

In the tower of Xardas - 10 candles and one chandelier. The lamps at candles and bowls are their (radius 250–300 cm), the layer does not touch them.

## Reference

- **A candle in life.** Laminar flame: drop above the wick, in a quiet room almost motionless, slightly "breathes" at 1–3 Hz. A normal candle has 3–4 cm; thick, with a thick wick, - up to 6 cm. There's a blue cup at the bottom, there's a dark zone around the wick, there's a yellow-white core, there's orange edges. There is no smoke or spark in a candle that burns.
- **Butter bowl** burns on a thicker wick: the flame is larger, about 10 cm, and slightly more mobile.
- **Original.** Candle - a column of 12 cm thick and about 25 cm high on a saucer; the tongue above it is about 20 cm, three times higher than the present, and ragged like a fire.

Source of the shape of the flame – `scripts/content/fire/candle_flame.py`, made for a street lamp ([lamp-plan](../city-hearth/lamp-design.md)).

## Approach

`scripts/content/fire/candle_set.py`:
- **Flames** — flipbook `candle_flame.py` (32 frame, loop 2 s), standing still (`steady`). Candle: cell 7,2 × 14,4 cm, flame around 6 cm. Bowl: 12 × 24 cm, flames around 10 cm.
- **Place.** Candle wick - at 1 cm above the top of the column (16,1 cm above the beginning of the model); the cup is under its edge, by personnel.
- **Twinkle** — slow and fine: 1,3 Hz and 8 % in candle, 1,8 Hz and 14 % in bowl.
- **Layer.** Removes 213 images of the original, adds 213 emitters.  `ZFLARE6` glare at bowls and lamps remain.
- **atlas** — outside git (`candle_flame.py OUT.dds`), the set falls as `OWN_CANDLE_FLAME.TGA`.

## Log

**17.11.2026, two-lap.**
1. The flame of the candle stood on the wick. The flame of the bowl hung in 10 cm above them: the bottom of the original picture at the bowl is lower than the candle.
2. Flame bowl lowered on 11 cm - stands in the bowl. Clip steam sent to the user.

## Acceptance

According to the clip of the couple "original | our" in the tower: a candle with 1 and 3 m, a second candle, a chandelier. The user's eye. Fences: The flames are on the wick and do not hang in the air;  3 m candle reads burning.

Unchecked: candles outside the tower (city houses, monastery), `ZFLARE6` glare next to the small flame of the bowl, view from 8–10 m.

## Ryzen (17.11.2026)

Candles and chandelier of the tower are filmed on Ryzen with trace and GI, the price is measured together with the rest of the fire: `xardas` 's place in the noise ([numbers and conditions](../fire-rest/README.md#ryzen-view-17112026)).

## How to reassemble

```sh
C="uv run --no-project --with numpy python scripts/content/fire/candle_set.py"
$C effects
$C layer --base ~/.cache/gothic-ai/base/<отпечаток>
$C pack --set candle-3 --atlas <candle-flame.dds>
```
