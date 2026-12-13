---
name: object-design
description: Design a GothicAI item or set before modeling. Use for design briefs, concept work and diagnosing why an object looks out of place.
---

# Designing the object by design

From the frame from the usual position of the player it should be clear what this thing is, who it belongs to and why it is here. For example, in a market box, the character is set by an olive-brown tree, dark joints and moss in the color of the yard. A flat gray board with identical iron corners loses this character even when the average color coincides.

For a new subject, first draw up a plan card. To parse the finished item, start with a comparison in the scene (8 step) and check the controversial decision by card. Go to [model Blender](../blender-3d/SKILL.md) after choosing a concept if the simulation is the task.

## Design and verification

1. **Peace and role in play.** The world is described in `docs/content-style.md`: "Mood,"Palette, "Wear"and "tear". Answer for subject:
   - what role does it have: decor, landmark, shelter, container, light, quest item or MOB with action;
   - what he tells the player about the place and the owner: poverty, trade, desolation, prosperity;
   - what are the game limitations: bbox and collision, MOB action, normal gaze distance.
2. **Place.** Find where the copies are (the census of the mixes, `positions.csv` set), and look around:
   - materials and colours of neighbours;
   - light: Sun, shadow, candle in the house;
   - regular distance and angle of the player.

   Watch the original in the game in its place. The object must belong to this scene: the same family of colour, the same wear and measure of detail as the neighbours.
3. **What the original reads.** Look at the original in the game for yourself. What the player understands in a second: silhouette, color spot, contrast, wear and tear. Write down two lists:
   - "Save –" what the original is in the scene.  Gothic is often color and painted wear in rough shape;
   - "improve" - for example, rough cubes instead of boxes, flat details, lack of parts.
4. **Origins.** Who made the object and what of: a local carpenter from roughly sawn planks, a blacksmith or a merchant who brought a rare product from the mainland. How old is the object, is it being watched, how it is used, where it is washed, rotted and darkened. From here the design is taken: boards of different widths, transverse slats, nails, rope, forged strip. It is a craft of the late Middle Ages, not an industrial thing.
5. **Anti-archetypes.** Tell me which stamp will ruin this particular thing. For the market boxes, it's the same size and tone of the whole pile, extra metal, pure gray wood in a warm scene. For an old chest - glossy and light edge finishing. If the stamp appears on the concept, add a specific ban to the brief before repeating.
6. **Design card.** One entry per subject before the concept, in the report of the set, section "Design". The user sees it with the concepts.
   - role in the game and what the subject tells the player;
   - place: Neighbors, Light, Distance;
   - preserve;
   - origin, construction in parts with dimensions in centimeters, fasteners;
   - material and how it ages;
   - color in words relative to neighbors ("darker walls, warmer paving stones, moss as in the seams"), and next to the number of the original as a limiter;
   - what to Avoid: The Anti-Archetypes of This Subject.

   For the set, add the common part: one tree, one iron, one dirt and one moss on all items of the place. The tiles of the set are derived from it, and not taken from the pilot by default.
7. **Concept in the scene.** For a new type of item, show the 2–3 user the option to choose from. In a fresh context, transfer `image_gen` the text of the card with the number of parts, dimensions in meters, proportions and prohibitions. Add style from [content-style.md](../../../docs/content-style.md). From the game frame measure the average colors of the object, its light and dark areas, walls, earth and moss. For palette, specify hex and describe the color relative to the neighbors. Pictures, textures and tops of the original in the generator concept do not pass.

   You need a 3/4 view slightly from above, a sheet in front, side and top on a transparent background (editing the first image) and the subject in its place in the scene. Compare the concept with the game frame next to. If the generator has led the palette into red or raised the brightness, check the brief and repeat. Save PNG in `~/.local/share/gothic-ai/content-sources/` and the registry has a `kind: concept` record with a prompt.
8. **Testing in the scene.** Take a shot in the game next to the original from the same camera, at a normal distance, not just a big one. Answer the questions:
   - do you know in a second that this is;
   - is it in the scene: palette, wear, measure of detail;
   - would have been taken by a Gothic player?

   If it's a foreign object, go back to the card, not the satin sliders. If the same thing has not been fixed twice by settings, stop, review the plan and show the user.

## Figures

Bbox, the anchor point, the budget of triangles and zones are hard: they are held by collision and play. The middle color and contrast of the original is only a limiter. Get away from them when the scene demands it, and write down why on a card. The matching average does not prove that the color is correct: warm boards, dark joints and moss spots give harmony, rather than a single number.

Original numbers limit design, not physics. Water, fire, light, reflections and wear are checked against how they look in life: what is made so in the original because of the 2002 iron of the year is not copied ([original spirit, contemporary performance](../../../docs/remaster-pipeline.md), user, 2026-11-01).
