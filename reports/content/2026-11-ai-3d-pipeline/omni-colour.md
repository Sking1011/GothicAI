# Color TRELLIS.2 in shape Hunyuan3D-Omni

 2026-11-04 user: Omni form over the original point cloud is better than TRELLIS.2 ("Omni is better"), license accepted ("Accept, put it in"). Omni grant form. The color of the items has already been accepted by the user in the circles `orig-set-3`…`14`: zones, dark iron, their fabrics ([decisions.md](../remaster/city-furniture/decisions.md)). The goal is to move the form Omni colour TRELLIS.2 the same thing and not start the color again.

## How they do it

- **Transfer of the attribute to the nearest point** — Data Transfer  Blender, `attribtransfer` in Houdini, baking from high to low in retopology. Our assembly line already does this twice:
  - `colour_clean` transfers the color of the raw TRELLIS bag to its pure shell;
  - `gen_prop.py` baking it from a tight sack to a game.
- **Pitfalls:**
  - fine detail: the board in 2 cm the nearest point can lie on the other side - check normal;
  - shifting the two shapes leads the color from the seam to the next detail - you need fitting, not just bbox;
  - what the second form does not have, for example, an extra leg, will receive the color of the nearest neighbor - such places should be measured and looked at.

## Current implementation

- **Turn.** `hunyuan_pilot.best_turn` finds a quarter of a turn between forms by the distance of Schampher. Omni  TRELLIS is built on one image, so there should be no mirrors; if it's found, it's a mistake.
- **Clean shell TRELLIS** (`clean.npz` with the color `high.npz`) closed, its normals are suitable for checking the side.
- **Everything else** — turning the object, inscribing the original to bbox, cutouts for its parts, zones - lives in `gen.json` in the coordinate system of the raw bag TRELLIS. So we put the Omni form exactly where the raw bag lay, and we take the `gen.json` without edits.

## Approach

1. Form Omni rotate on the found quarter and write on each axis in bbox pure shell TRELLIS.  10 steps ICP over 20 thousand points: shift and scale on axes.
2. The color of each vertex of Omni is from the surface of TRELLIS along the Omni normal beam, in both directions the near hit to the edge turned there (scalar product > 0,3), not further than 3 % of the size. Color interpolated by triangle. Without hitting, the color of the nearest peak is taken. Ray counts Embree from out open3d (`RaycastingScene`).
3. Gambling mesh – thinning the form of Omni to the number of tops `low.npz` TRELLIS. The Omni shape is solid, so thinning it does not tear.
4. Limiter: the proportion of Omni vertices whose beam hits TRELLIS. The rest took the color of the nearest peak - these places I look with my eye.

## Acceptance

- **My look:** render with the color of the tops "TRELLIS | Omni" for each item.
- **Game:**  `city-furniture.bench`, `orig-set-14` pair (received set) | form set Omni.
- **The user decides** pair-to-play.

If the transference does not hold color, the spare path is its color for the shape Omni: Hunyuan3D-2.1 Paint (21 GB video memory – a window with the services stop `dev-ubuntu`) or texturing a given form in TRELLIS.2.

## Log

- **2026-11-04, `omni-set-1`.** The first way is the nearest top of TRELLIS with the same normal. In the game, he lost the shading of a rich buffet and table: the proportion of iron in the satin fell by half (buffet 1,35 % → 0,61 %, table 1,16 % → 0,51 %). The reason: TRELLIS builds strips per centimeter above the door, and Omni builds a flat door.  TRELLIS 2 has millions of vertices in its skin, and even the nearest 32 vertices cover only ~6 mm around the point, so that the top of the stripe does not fall into the sample. The penalty for displacement along the normal did not help: the strip did not fall into the sample. A beam along the normal returned stripes on a sheet of top color.
- The rivets of a rich stool are not visible after that: the Omni form does not have their volume, and the color without the volume on a dark tree is almost impossible to read.
