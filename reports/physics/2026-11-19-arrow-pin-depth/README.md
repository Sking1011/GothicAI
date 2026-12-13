# Depth of landing of arrow

2026-11-19. Note to the correction of landing protruding arrows ([fire-arrow](../../content/remaster/magic-fire/weapon.md#fire-arrows-circle-1-2026-11-19)).

## Previous state

The arrow was placed so that the point of hit coincided with the beginning of the arrow grid. Grid `ITRW_ARROW.MRM`
lies along X: the edge on −71 cm, the tail on +23 cm, the total 94 cm. The projectile matrix deploys −X during the flight.
Therefore, 71 cm arrows went into the ground or into the body along with the tip. In the torso of NPC with a thickness of about 30 cm
point came out of the back. Outside, there was only plumage, and the fire of the fire arrow burned under the ground.

## Like the original

`oCAIArrowBase::ReportCollisionToAI` ([g2-rmk](https://github.com/Hedede/g2-rmk)):
- the arrow collides with its frame, that is, the point, not the middle;
- it only gets stuck in a tree: the physics turns off, the arrow moves to 15 cm deep along its axis;
- from the ground and stone bounces and lies down, through 20 with disappears;
- it does not remain in the body: it disappears almost immediately.

## Solution

Our arrows, as before, stick out wherever the projectile has stopped. Only the depth changes: the point goes beyond the point
depth-entry. The length from the beginning of the net to the tip is taken from the frame of the grid, so the bolt has its own.

| Surface | Depth of the point, see | Why |
|---|---|---|
| Tree (`WOOD`) | 8 | smaller than the 15 cm of the original: the real arrow enters the board for several centimeters, the fire arrow’s pack remains outside |
| Land, grass, snow, no group (`EARTH`, `SNOW`, `UNDEF`) | 15 | soft ground holds the arrow deeper than the tree; corn-bag |
| Stone, metal (`STONE`, `METAL`) | 2 | the arrow stopped by the stone after the rebounds rests on the point |
|  NPC body, living or lying | 12 from the point of entry | the tip and part of the pole inside, the point does not come out from the back |

Numbers are selected by appearance, not measured: the front of the arrow should be read from the outside. Fire boom pack - 19 cm per
it is everywhere outside except the ground where it burns at the surface.

Length from the beginning of the grid to the tip - along the frame of the grid of the object along −X (`ArrowDepth::tipLength`): in `ITRW_ARROW` 71,0 cm,
 `ITRW_BOLT` 17,9 cm. The object without a grid or frame is put in the old way, the beginning of the grid at the point of hitting.

**A turn on the stone.** The arrow stopped by the stone after the rebounds carries in the matrix the direction after the last rebound
reflections: the point looks from the stone. A shift on this axis would have drowned almost the entire arrow in stone. So if the point is not
the arrow is turned on the incoming flight (`hit.incoming`, `ArrowDepth::faceSurface`) and
enters the point on 2 cm. A sheer shot at a flat stone after four rebounds stands on the edge the decision (of the leading one
2026-11-20).

## How tested

`gothic-placed-items-contract` (`arrowEffects`), real shots at Harad: the ground is the edge of 15,00 cm behind the point
the beginning of the 55,96 grid cm in front of it; bolt - 15,00 cm in length; fire-arrow in the ground 3,96 cm above
surface; tree - 8,00 cm; stone after stopping - 2,00 cm, the arrow looks at the stone; body - 12 ± 1 cm behind the point
the entrance, the sack outside, the arrow follows the bone; the preservation returns arrows on the previous matrices. Test setup
`arrow-sticking.bench` the point of the arrow in the world is compared to the depth of the material (`scripts/arrow_sticking_compare.py`).

Corrected: The arrow that hit the stone at the beginning of the step now bounces off ([physics, 2026-11-20](../../../docs/physics.md#plan-and-log)).

Limitation: When the point of entry into the body is unknown and the hit is taken in the center of the body, the point is placed in the center.
