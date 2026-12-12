# Concept: Volume of Khorinis shingle roofs

Asset `city-roof-volume`. Relying on [plan-sheet](intent.md). There is no new form here: the accepted performances of failures and edges are transferred to all roofs of the city’s shingle.

## What's transferable

- **Failures** —  [`harbour-roof-holes`](../harbour-roof-holes/intent.md) performance, accepted by the user in 2026-10-26: "In short, I'm fine with it". Through both skins along the drawn outline, the walls are a dark `OWN_ROOF_HOLE_WALL`, rail 10 × 4 cm and rafter 16 × 20 cm from the roof beam above the residential - veil `OWN_ROOF_HOLE_SHADE` (18 % of light from the inside).
- **Crom** — execution [`harbour-roof-edge`](../harbour-roof-edge/README.md) after three rounds of M2 (2026-10-30): ends of the gontine row 0 seamlessly `roofs-8`, starting row 1,8 cm, row steps at the wind beam.

## What's new

| Location | Design | Size, cm | Why |
|---|---|---|---|
| large roofs: brothel, taverns, houses near the market, Matteo's shop, warehouse | dips on each square of texture that lies on the ray | drawingly | the texture is repeated on the ray, the pattern of dips is also |
| failure without internal skinning under it (house by the market B052, part of the stingrays of the warehouse and the city tavern) | closed bottom of `OWN_ROOF_HOLE_DARK` at a depth of 30 cm, walls to it | 30 | you can't see through the hole the sky through the house |
| failure at the boundary of a piece of the world that extends beyond its triangles | remains painted | — | half a hole in the next piece is not cut |
| edge piece-line | not considered edge: the roof goes further in the next piece | — | otherwise, the rays would have stood in the middle of the sting |
| face `ROOF_01` facing down lower side (of overhang at the warehouse, the entire shingle of the lighthouse) | no failure, no edge | — | it has no ends or failures from below: what is built would have stood inside out |
| slat or rafter, the upper corner of which is not under the shingle | it's not set, it's a failure | — | rays of large roofs bent: a straight bar on the next triangle goes out |
| slip-up ray-break | remains drawn: the neighbor of the panel is only a triangle in the same plane (up to the 4°) | — | after two stingrays, the failure broke: the sky through, rafted with fragments |
| light and normality of new peaks | from the starting surface at this point: the skin - its skin, walls, timber and edge - the shingle; smooth-out | — | the light of the nearest peaks of the base and the normal edge made the shingles of large roofs darker on the surface 7–42 % |

## Materials

`roofhole-materials-2` = `OWN_ROOF_HOLE_SHADE`  `OWN_ROOF_HOLE_WALL` is bytes like in `roofhole-materials-1` + `OWN_ROOF_HOLE_DARK`: smooth dark color of the painted dips `roofs-8` (linear RGB 0,0024 / 0,0019 / 0,0013),  1 roughness, without collision ([`roof_hole_shade.py`](../../../../scripts/content/world/roof_hole_shade.py)).

## Scripts

[`city_roof_holes.py`](../../../../scripts/content/world/city_roof_holes.py)  [`city_roof_edge.py`](../../../../scripts/content/world/city_roof_edge.py) calls pilot `roof_holes.py` and `roof_edge.py` with city frame and new modes. Pilot B037 and pieces of M2 the same scripts are reassembled into the same triangles UV materials (`world_edit.py compare`, 2026-11-02).
