---
name: sound-design
description: Inventory, design and audition GothicAI game sound effects, creature calls, ambience, movement, combat, magic, interactions and UI sounds. Use for the non-voice SFX atlas and event bindings. Excludes speech, character voice acting and soundtrack composition.
---

# GothicAI sound design

Start with the [effects workspace](../../../scripts/content/sound-design/README.md). Work at the requested level, from a single event or lookup to a complete family of effects. Keep dialogue, character vocals and the soundtrack separate.

## Find the sound

- Use the local atlas or filter its TSV files by event, model, animation, world or filename. Follow one event through its variants, shared recordings and source references. For example, check the wolf's warning against its attack and idle calls. Use the actual model and frame to place the attack transient.
- A preset can select silence. Preserve intentional gaps and repeated slots when estimating variety. A missing numbered file interrupts the chain. Check the exact request, including the extension, before concluding a new sound is needed. A similar name is a lead to verify.
- Distinguish the base inventory from what a live installation plays. Check overlays and direct callers when relevant. A trigger in the data does not establish that the sound played or was audible.

## Design a take

Use Gothic II as a reference for the effect's purpose, scale and rhythm. Measure only what informs the work, such as onset, body, decay, spectral emphasis, pause frequency, variations or loop length. Keep source recordings private. Build original takes from your own recordings, synthesis or appropriately licensed material with the source and terms recorded.

- **Creatures** — Keep a recognizable identity across states. Make warning, attack and pain distinct by ear. Vary timing, texture and effort without losing the cue that helps a player react.
- **Movement, impacts and objects** — Match contact to the animation. Separate the action from the surface, weapon or target material. Compare repeated steps or strikes at gameplay speed.
- **Ambience** — Check the bed and individual sources separately. Leave space between calls. Listen across a seam, at the edge of the source radius and across a day or night change.
- **Magic and interface** — Check the sequence of charge, cast and impact, or the feedback to a single input. Check repeated triggers for buildup and masking.

Keep editable layers, a lossless master and listening notes with the event ID and version. Check positional sounds in mono and audition the intended game encoding. A working music codec does not establish support in the SFX loader.

## Verify the requested result

For a design request, provide a local listening copy and identify what remains untested. For integration, use the [staging and game checks](../../../scripts/content/sound-design/README.md#game-checks). Compare the isolated take and in-game mix. Include the event, scene, timing and evidence for any defect. Follow [asset-manifest](../asset-manifest/SKILL.md) when delivering, replacing or accepting assets. An atlas or preview leaves the installation unchanged.
