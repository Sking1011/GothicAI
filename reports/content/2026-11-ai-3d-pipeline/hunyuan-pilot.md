# Pilot: Hunyuan3D-2.1 and Hunyuan3D-Omni vs TRELLIS.2

 2026-11-04: "Hunyuan3D, let's try this model here.". Earlier Hunyuan3D 2.x was excluded under license ([generator 3D](../2026-10-3d-generators/README.md)).

## License

Tencent Hunyuan 3D 2.1 Community License: the exit cannot be used and shown in the EU, UK and South Korea. Omni is built on 2.1 and comes under the same family of licenses. Pilot in-house:
- mixes, renders and numbers lie outside git, in `~/.local/share/gothic-ai/remaster/hunyuan-pilot/`;
- in the game and in the videos nothing goes to the decision of the user under the license.

## What's open

On Hugging Face at Tencent open-mindedly 2.1, 2mv, 2mini, Omni and Part; 3.x closed.

| model | entrance | exit | videomemory |
|---|---|---|---|
| **Hunyuan3D-2.1** | picture | shape; separately PBR texture |  10 GB form, texture 21 GB |
| **Hunyuan3D-Omni** (3,3 billion) | image and control: box, cloud of points or voxels | form | 10 GB |

Omni it responds to the main failure of generators in our pipeline. They do not hold the proportions of the picture: the shields of a simple bed are twice higher, the buffet tier is low there is no room for a bed ([decisions.md](../remaster/city-furniture/decisions.md)R1 circle 3). Therefore, the B route fits the generator's interference in the original bbox along each axis, stretching it. Omni you can give the original bbox or cloud of points of its mesh. The original mix is a substrate allowed by the 2026-10-22 solution: it specifies the shape, and the grid builds a generator.

## How do I compare

- **Input.** Same ones 12 route-picture Bon which TRELLIS.2 I was building a set `~/gothic-ai/mesh3d/inputs/20261103T052356Z-furn-set-orig-1-55380` on `dev-ubuntu`.
- **Three forms for the subject:**
  - TRELLIS.2 (already, `gen/<item>/high.npz`);
  - Hunyuan3D-2.1 picture-wise;
  - Omni on the picture and the cloud of the original points, a spare version - on bbox.
- **Numbers per subject:**
  - proportions before entering bbox: the ratio of the parties to the original; the closer to 1, the less stretching;
  - net cleanliness: open and non-manifold ribs, number of pieces;
  - time and peak of video memory.
- **Eyes.** "The | Image Original | TRELLIS.2 | 2.1 | Omni", forms without texture, workbench with kaviti, three angles.

 2.1 (21 GB is a stop for all gaming services on `dev-ubuntu`) I only do if the Hunyuan form wins.

## Acceptance

Hunyuan it is suitable for TRELLIS.2 if the user sees that the forms are not worse. Numbers are limiters:
- Omni keeps the proportions of the original within 10 % on each axis;
- netting TRELLIS.2.

## Results of the run (2026-11-04)

Numbers, sheets and mixes - outside git, in `~/.local/share/gothic-ai/remaster/hunyuan-pilot/` (`README.md`, `measure.json`, `sheet.jpg`): Hunyuan license does not allow EU entry United Kingdom and South Korea, and the repository is public.

- All three forms of Hunyuan were built on `dev-ubuntu` next to gaming services, without stopping them phased (unloading of parts of the model on the Internet CPU, `hunyuan_run.py`).
- **Omni point-cloud** — the only one who holds both acceptance limiters: the proportions of all 12 items within 10 % and a grid of one piece without non-manifold ribs. The proximity to the original is partly from the entrance itself: it is given the points of the original.
- **Omni by bbox** he holds a box, but builds his own design inside (the rich chair has a cross for four beams instead of three).
- **2.1 steering** proportions hold worse than TRELLIS.2, on one subject substituted a floor plate under the table.
- **TRELLIS.2** it gives the clearest detail, but a grid of many pieces with non-manifold ribs.
- Density in all – from hundreds of thousands to millions of faces: for the game the form is simplified in any case.

The decision is up to the user on the sheet: is Omni suitable for points in place of TRELLIS.2 and what to do with the license.  2.1 (21 GB of video memory, service stop) – only after this decision.

**User's verdict 2026-11-04** "Omni is better" — Omni is better on the original point cloud TRELLIS.2. It is only available after the user has decided to use the license (section "License").
