# Pilot: Dividing the mesh into parts by model

Step 4 from [pipelineage](README.md).  2026-11-03 user: "Let's try," then "Both, side by side" - both candidates next to each other.

## What's with your hands now

On the B (`gen_prop.py`) route, parts of the fabric, canopy, mattress replace part of the generator's mesh. What part is the box set `own.cut` in `gen.json`The edges, whose center lies in the box, are removed. Boxes are removed from the mix with eyes:

| subject | box | cut-out |
|---|---|---|
| `bed-o` (bed-bed) | 1 | sack |
| `bed-rich-o` (noble-bed) | 1 | bald-and-pad |
| `bed-master-o` (master-bed) | 8, one-on `any` | canopy, curtains, mattress, blanket |

Iron zones at the table, cabinets and chairs are distinguished by the color of the tops (`zones.iron.colour`) - this is already automatic.

## Candidates

- **P3-SAM** (Hunyuan3D-Part, Tencent). Native 3D segmentation of the mesh into parts without signatures: cloud of mesh points → signs of Sonata → masks of parts. For us, what parts of the fabric, decides the person, clicking on the part instead of boxes.
  -  Tencent Hunyuan 3D-Part Community, 5c section: exit cannot be used or shown in the EU, UK and South Korea. Internal pilot: results do not go to git, game and videos before the user’s decision under license.
  - X-Part (we don’t) need to build our own parts. His weights and not laid out.
- **SAM 3** (Meta, SAM License, like DINOv3  TRELLIS.2). Segmentation of pictures by text: "mattress", "blanket", "curtain". Lifting the meddling: renders with several views plus the face number in each pixel, the voice of masks on the edges. It gives a sense immediately, no click is needed.
  - Libra closed: access is accepted by the user Hugging Face.

## How I measure

- **Input** — the generator interferes as it cuts `gen_prop.py`: `low.npz` (game) and `high.npz` (dense, with color), set by the same rotation and incorporation into the bbox of the original.
- **Reference** — the facets that remove the `cut` boxes of the current `gen.json`. For them, this is the accepted result: the 9 and 14 sets are accepted by the user.
- **Figures** — on the game grid, share by area:
  - IoU standard-piece;
  - extra: a tree that has gone into fabric;
  - missed: The cloth left in the tree.
- **P3-SAM** without signatures: the best assembly of its parts - part is considered fabric if it is more than half of the standard. Plus the number of parts that a person would have to choose. That's how it measures whether the boundaries are right.
- **SAM 3** — in its own text, without fitting to the standard.
- **Time** videomemory.
- Second Measurement: `cupboard-rich-1-o` and `chair-rich-o` Iron vs. Mask by Color.

## Acceptance

Candidate fits in the pipeline if on three beds:
- IoU tissue ≥ 0,9;
- on the master’s bed excess and missed less than 5 % of the area of each;
- work of a person – no more than the selection of parts by click (P3-SAM) or one line of text on the subject (SAM 3).

Eye: a sheet of renderers "standard | P3-SAM | SAM 3" for each bed. The edge of the fabric should go along the seam, not in a straight box.

## Hod

- 2026-11-04: P3-SAM delivered to `dev-ubuntu` (`~/gothic-ai/parts/`, your venv) and run on five items next to the services. Numbers and sheets - outside git, `~/.local/share/gothic-ai/remaster/parts-pilot/`, under license.
- SAM 3 waiting for the weights on Hugging Face.
- 2026-11-04: user — "Skip SAM 3". Pilot closed on P3-SAM.

## Outcome

- **P3-SAM finds bed fabrics in parts.** On a simple bed and bed of the nobility, it's one part per click, on the master's bed, nine parts. The border runs along the edge of the mattress and folds, not in a straight box. Where it diverges from the boxes, usually the box is wrong.
- **He doesn't emit iron:** stripes - one surface with a tree. For iron, there is a mask by color.
- **In the pipeline it can be put instead of boxes `cut` as a list of selected parts**, but only after the user's decision under the license (section 5c). Without it, it remains an internal markup tool, and its results don’t go into play.
- **Running:** `scripts/content/mesh3d/p3sam_run.py`  `dev-ubuntu`, grade and sheet — `parts_pilot.py score|sheet`.
