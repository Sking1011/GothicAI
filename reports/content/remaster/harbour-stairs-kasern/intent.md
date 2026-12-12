# Original Plan: Stairway from the port to the barracks

Asset `harbour-stairs-kasern`step M2 [world-plan](../../../../docs/world-detail-plan.md#implementation-plan), Stairway "to the barracks (`HARBOUR_STAIRS_01`piece 0_0)".

Sources:
- original frames - [`harbour-stairs-kasern.bench`](../../../../scripts/content/harbour-stairs-kasern.bench) script [camera](cameras.json); walk — [`harbour-stairs-kasern-walk.bench`](../../../../scripts/content/harbour-stairs-kasern-walk.bench);
- geometry and UV: A Piece of the World `NEWWORLD/0_0`;
- the first staircase of the port ([report](../../2026-10-harbour-stairs/README.md), [`harbour_stairs.py`](../../../../scripts/content/world/harbour_stairs.py)).

The original frames are not provided to the generator; the piece of the world is governed as a (derivative the user's decision 2026-10-24).

## Why is this ladder

The plan called the second staircase `HARBOUR_STAIRS_03`. According to the census of pieces, this material is only at the temple portal in the lands of the trolls - five small stairs `S:TROLLPORTADDON01…07` (pieces `12_3`, `13_3`), outside the quarter. Main session (2026-10-30): name in plan is a mistake, make ramp `HARBOUR_STAIRS_01` in `NW_CITY_HABOUR_KASERN_07`, piece `0_0`, in the same way as `stairs-3`, with the same height and depth of steps.

Other `HARBOUR_STAIRS_01` ramps without steps in and near the port (edge census of pieces, not made):
- A piece of `0_0`, x 5715–6097, z 3883–4422 - second climb to the barracks, at `NW_CITY_HABOUR_KASERN_19`, 13 m²;
- A piece of `1_0`, x 6398–6880, z 4326–4718 - ibid., `NW_CITY_HABOUR_KASERN_20`, 13 m²;
- A piece of `0_-1`, x 5221–5432, z −778…−545 is the `S:SCHMIED`,  `NW_CITY_SMITH_01_03`, 3 m².

Beyond the port: ramps at the temple square (`1_-1` at `NW_CITY_MERCHANT_TEMPLE_FRONT`, `1_0` at `NW_CITY_MERCHANT_REMPLE_PLACE_03`), upper Quarter (`2_-1`), Lighthouse (`-1_2`), Sewerage and Hotel (Sector `CTYTHIEV`, `HOTEL`).

## Setting

- Passage from the yard at the port to the barracks: a stone staircase between high mud walls, above it a half-timbered house. Guards and port residents walk.
- The player sees it from the bottom, from the courtyard, and climbs it.

## Main feature

- Two `NW_HARBOUR_STAIRS_01` marches with a platform between them, along the 6 drawn steps on the march (one square of texture on the slope): light foot - 42 % of the period, dark step — 58 %.
- Measurement (correction reconciliation): each march rises by 2,25 m; drawing stage - 37,5 cm. Upper march - 4,00 m wide, 3,50 m horizontally. Lower - trapezoid: at the foot of 2,45 m (its obliquely cuts the yard), at the top 4,50 m; on the sides of 2,92 and 3,57 m horizontally.

## Silhouette and proportions

- The ramps enter the side walls and into the platform without gaps; the edges of the marches - the former peaks.

## Original features by intent and constraints

| Damn it | Class class | Action |
|---|---|---|
| steps drawn on a ramp | restriction | real steps: 6 on the march as drawn |
| drawn 6 steps on 37,5 cm on march | restriction | 8 steps on 28,1 cm - the height of the first ladder (`stairs-3`, 26,7 cm) with the previous rise of the march; each step takes one painted texture period |
| step-back | limitation (drawn shadow) | on the real stepping stone - a light strip of stone, the shadow gives the engine (lesson of the first staircase) |
| slant-cut | design | we keep: the sides of the steps go along the former ribs of the march |
| rung-line | plunder |  4 cm on each edge, like the first staircase |

## Ambiguities resolved by our own design

- Profile of the edge of the step: 4 chamfer cm, as in the accepted first ladder.

## Contrasts to preserve

- Old stone staircase: steps with an erased edge, like the first staircase, not a new flat masonry.

## District rules

- Embankment and port ([art-bible](../../../../docs/khorinis-art-bible.md#port-and-poor-quarter)). Texture of the steps is common with the embankment (`quay-4`), it is not touched.

## Preservation checklist

1. Staircase on 1 and 2 in the same place, the same width and with the same number of marches and platform?
2. The lower march on 1 and 2 is also obliquely cut at the foot of the bridge?
3. The tone of the 1 and 2 steps is the same: the steps are neither lighter nor newer? If not, where is the lighter.
4. Walls on the sides, courtyard and courtyard on 1 and 2 are the same?

## Properties of our frame

P1. The steps are three-dimensional: the steps are visible and stepping, and not the pattern on the inclined plane.
P2. The steps are not darker than the stone around and do not glow: there is no double shadow on the stepping stone.

## Deviations

Number of steps: 8 per march instead of 6 drawn - step height as the first staircase. The decision of the leading session 2026-10-30: "Height and depth of the steps are the same as the `stairs-3`; they should be walking". The depth is different (36–45 cm vs. 33,3): the rise and take-out of the march – the original. The first ladder accepted by the user 2026-10-25.
