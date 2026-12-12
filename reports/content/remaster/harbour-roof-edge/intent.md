# Original idea: Crop of the shingle roof of the port huts

Asset `harbour-roof-edge`, step M2 [world-plan](../../../../docs/world-detail-plan.md#implementation-plan). Sources:
- original frames - [`harbour-roof-edge.bench`](../../../../scripts/content/harbour-roof-edge.bench) script [camera](cameras.json);
- geometry and UV are chunks of the `NEWWORLD/0_-1` world (B031, B037) and `NEWWORLD/0_0` (B035, B036), block census [`census.csv`](../../2026-10-harbour-house/census.csv);
- gontin layout – our `roofs-8`: `shingle_bake.py layout --seed 1`, statement [`roof01-shingles.json`](../../../../data/content/world/roof01-shingles.json).

The original frames are not provided to the generator; the piece of the world is governed as a (derivative the user's decision 2026-10-24).

## Setting

- Huts of the poor quarter of the port ([art bible, port](../../../../docs/khorinis-art-bible.md#port-and-poor-quarter)): fishermen and day laborers, old houses, roof patches, but not changed.
- The player walks along the alley under the most overhangs: the hut cornice at a height of 2,8–3,3 m above the ground, two or three meters from the eyes. The stingrays are visible from above, from the road to the upper city.

## Main feature

- Ground roof `NW_CITY_ROOF_01` - large gontins in rows overhead, moss, dips ([plan-sheet](../city-roofs/intent.md)). In the hut 249 m² squint B035 (three huts) 739 m².
- The edge of the original is **plane thick**: a ray is one square of texture on V (cornice on V 1,013–1,021, skating on 0,001–0,019), on U - half square. On the eaves, the painted gontins of the 0 series end at the edge, their drawn end (dark line under the row) stands on V 1,018, in 1–3 cm behind the edge.
- In the world of gontine on the ray of the hut - about 74 × 46 cm (square texture 13,4 × 6,8 m lay on the slope 6,4 × 4,6 m).

## Silhouette and proportions

Measurement of sections on a piece of `0_-1`, B037 stingray above the entrance:
- **cornice:** ridge-side top-corner `WOODBEAM_02`; the outer face of the board goes from the edge down to 30 cm and outward to 5 cm. The sleeve is not covered with a sleeve;
- **fronton:** along the slope lies the wind beam `WOODBEAM_02` 32 × 30 cm, its top is in the plane of the roof; horn breaks off at its inner edge;
- **skate:** skateboard; stingrays converge without common peaks.

Number of edges by editing reconciliation: in `0_-1` — 20 cornices, 16 pediments, 32 skate;  `0_0` — 36 cornices, 28 gables, 24 skate.

## Original features by intent and constraints

| Damn it | Class class | Action |
|---|---|---|
| roof-line | restriction | at the cornice - the ends of the gontins of the 0 series on the painted seams, the thickness of the bake (2,2–3,2 cm), under them the starting row 1,8 cm; on the pediment - the ends of rows with a saw over the wind beam |
| head-shoulder and the wind beam is flushed | restriction | the shingle goes behind the front board on 3–6 cm (drop-drop); windbeam remains open |
| rows and seams of shingle, moss | design | the ends stand exactly on the painted seams and the line of ends; squirting-colored |
| skateboard | design | unmoved |
| self-constructing curvature (P2) | design | the edge is still on the edge of the ramp, nothing straightens; baking-side |

## Ambiguities resolved by our own design

- The thickness of the edge: the original does not have it. We take the thickness of the gontins from the `roofs-8` bake (historically punctured gontins 2–3 cm at the end) and a double row at the eaves, as the roofers put the roofers. Thin is read new ([default 9a](../../../../docs/remaster-defaults.md)), so no thinner than a baking.
- On the pediment, the ends of the rows rise above the painted field on 4 cm deep into the ramp and end on the inner edge of the wind beam: the beam is the main line of the pediment, it is not closed.

## Contrasts to preserve

- Poor but residential: the edge is torn, of different lengths, with gaps between the gontins, but does not fall apart. A "new" edge should not be on the edge.

## District rules

- [P1](../../../../docs/khorinis-art-bible.md#rules-of-the-quarters) — humidity; [P2](../../../../docs/khorinis-art-bible.md#rules-of-the-quarters) — crookedness. Area: huts B031, B035–B037.
- [Oh1](../../../../docs/khorinis-art-bible.md#general-materials): the texture of the shingle is common, we do not touch it; the ends take its color.

## Preservation checklist

1. The silhouette of the roof - stingrays, skates, cornice and pediments - on 1 and 2 are the same? If not, where is different.
2. The shingle rows on the ray on 1 and 2 are the same: the same width of the gontes and the same number of (rows within the same range)? Name both numbers.
3. Failures in the shingle on 1 and 2 in the same places and in the same place?
4. Moss and shingle tone on 1 and 2 are the same: roofing is neither lighter nor cleaner? If not, where is the lighter.
5. Frontal board under the eaves and wind beam gable on 1 and 2 in the same places and the same width?
6. The cornice on 1 and 2 is as uneven as the stingray (drainage, curvature)? If not, where is it more smooth.

## Properties of our frame

P1. At the edge of the roof is visible thickness: on the cornice - the ends of individual gontins with gaps between them, on the pediment - the steps of rows; it's not one smooth bar on the edge.
P2. The edge is not lighter than the shingle next to: there is no bright new bar along the edge. The ends are darker than the face of the gontine, like raw end fiber, but with slits and different lengths, rather than a solid black contour.

## Deviations

No. Edge thickness is the volume where the original did not give either volume or pattern: add without changing the (main part user decision 2026-10-24, [world-plan](../../../../docs/world-detail-plan.md#rules)).
