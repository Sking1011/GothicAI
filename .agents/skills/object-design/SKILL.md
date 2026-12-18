---
name: object-design
description: Design GothicAI props, equipment and item sets before modeling, prepare concept briefs, or diagnose why an item looks out of place in a scene.
---

# GothicAI item design

## Context

Identify the item's gameplay role, owner, setting, lighting and typical viewing distance. When diagnosing an existing item, start with the in-game comparison below.

- For a replacement, inspect the original in place. Respect measured bounds, pivot, collision, interactions and triangle budget. Match material zones to the parts used. An unused iron zone does not require adding straps to a [crate](../../../reports/content/2026-10-crates-redesign/README.md).
- For a new item without an original, derive scale and placement from use. For example, size a [quiver](../../../reports/content/2026-11-quiver/README.md) to fit the wearer's armour, arrow length and reach.

## Design card

Before drawing concepts, record the context and these decisions in the item report. For a set, define a shared palette and materials. For [remaster](../remaster/SKILL.md) sets, use its `intent.md` and `concept.md` templates as the card. Keep `Preservation checklist` and `Deviations`. Follow the [remaster pipeline](../../../docs/remaster-pipeline.md) for rendering and approvals.

- What players should recognise at a glance, what to preserve or improve, and which visual clichés to avoid.
- Who made it, how the parts fit together, their dimensions and fasteners, and where use or weather leaves marks.
- How the palette relates to nearby materials. Sample light, midtone and dark areas of the scene in sRGB hex. Treat colour and contrast as guides and explain departures. Matching the average alone can hide a loss of detail.

## Concepts

Give `image_gen` a fresh context with the written brief, part counts, proportions, dimensions with units, exclusions and [style guide](../../../docs/content-style.md). Keep original screenshots, textures and mesh data out of the concept prompt.

For a new item type, show the user the card and two or three distinct options in context. Check hue and brightness against the scene. After the user chooses a design, prepare a three-quarter view for modeling. Edit that image to produce matching front, side and top views on a transparent sheet.

Keep source PNGs in `~/.local/share/gothic-ai/content-sources/` with the exact prompt and SHA-256. For remaster sets, use `remaster.py import` with `--role concept`. For standalone concepts in the [registry](../../../data/content/registry.jsonl), use `kind: concept`.

## Acceptance

After selection, use [blender-3d](../blender-3d/SKILL.md) if modeling is requested. At gameplay distance, compare the replacement and original from the same camera. For a new item, assess it in use against its surroundings. Check silhouette, function, wear and palette. If the item still feels out of place, revisit the design card before retuning the atlas.
