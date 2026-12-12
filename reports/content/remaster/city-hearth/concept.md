# Concept: kitchen and hearth

Asset `city-hearth`, [plan-sheet](intent.md). Models in Blender according to `image_gen` concepts and the original measurement. The original mesh lies with a substrate only for reconciliation of dimensions, nodes and landing. The work is in three waves (design list, "Order of work"). This file describes the 1 wave, the open fire.

## Wave 1: Open fire

Six visuals: boiler, fire, pan, tripod, fire, brazier. They stand at the huts of a poor quarter, at the fishermen, at the lighthouse, in the sewers and in camps outside the city - just in 160 places on the island. Fire above them - engine effect; the model holds the coals and a place for fire.

### Common to the wave

One stone, one iron, one coal with ash, one tree for all six objects.

- **Stone** — cornstone, gray-brown, angular, of different shapes. At fires, the inner side is smoked to black, the outer side is in dust, moss only on the lower stones. Middle originals: stones of the fireplace `MOSTSTONES02` — `#3F382E` (dark `#29241C`, light `#575045`); firestone `NW_NATURE_STEIN_06` — `#524E31`.
- **Iron** — forged and cast, almost black, greenish-gray, matte. The bottom of the soot, the dried brewing streams at the edge, the rust only on the edges and at the rivets. Metallicity 0, like a barrel. Middle originals: `MOMESMELT01` — `#292F26` (dark `#151814`, light `#71695C`); grill `MOMEKETTLE01` — `#282620`.
- **Coal and ash** — the stains are full of orange, and the slits are full of orange; around gray ash `NCODFLGREY01` (`#3C382E`), charred ends of logs.
- **Tree** — logs with `NW_NATURE_BARK_01` (`#65563C`), poles and bars dark, `MOWOWOODS01` (`#31241D`), ends at the fire are charred.
- **What's in the dishes** —  2026-11-01 user decision after [research](water-research.md): "Soup, cold, water". The dishes on the fire hold the soup, the cold - water. The boiler stands on the fire (in the city of 2 boiler and 2 fire, outside the city of 6 and 5), the tripod pot hangs above the fire, the boiler of brazier stands on the coals. So, in all three - soup: brown-green, opaque already on 3–5 cm, the wall is lighter, greasy highlights, floating pieces of cabbage and leaching, above the pot on fire pairs. Water with rusty bottom and plaque remains for cold dishes. Wide bochan without fire in the yard of the port - a separate model, the set does not include. The pan holds a dark shiny fat. The sign of liquid in the frame is glare and ripples, not color ([research](water-research.md), section 1). Clarification of the same day: there is no fire under the boilers - a fire under the mob boiler without flames, `CAULDRON_BUBBLES.PFX` bubbles are only in Edda's boiler, the fire burns at 4 tripods from the 7. The boiler is replaced by the name of the visual, the contents are one for all. User: "Soup, fire Edde". All pots are soup: the pot stands on the hearth all day, and after the fire there is a brew in it. Under Edda's boiler is a fire with steam over the boiler - her bubbles say that the boiler is boiling, and the flame in 2002 year there was not put. The original bubbles hanging over the soup go away.

### Item cards

**Cauldron (`CAULDRON_OC`).**
- The role is a mob whose NPC cooks; poor-sign meal. Edda's cauldron feeds the poor.
- Place - on the ground against the hut wall, in the shadows, the player passes in 3–6 m.
- Save:
  - pellet-shaped;
  - jog-belt;
  - rock-landing;
  - black-tone;
  - boiling.
- Improve: round instead of ten faces, edge thickness, rivets in volume, flat surface of the brew.
- Origin and construction:
  - squirt-forged iron-sheet cauldron; ⌀ 0,86 m, height 0,80 m, edge 1,5 cm;
  - belts - 5 cm bands with rivets through 10 cm.

  Used every day: soot from the bottom to the middle, brew streams at the edge.

**Fireworks (`FIREPLACE_GROUND`).**
- The role is a mob place of fire under the boiler.
- Save: uneven ring of 8–9 stones 1,1–1,2 m, up to 0,16 m, coals in the middle.
- Improve: stones are crushed and different, coals and ash volume, a couple of charred logs.

**Pan (`PAN_OC`).**
- The role is a mob that fries fish.
- Save: bonfire of the same kind, low tripod 0,4 m, flat pan   0,5 m with long wooden handle.
- Improve:
  - tripod - three dark wooden bars, like the original, are tied under a pan, the ends of the fire are charred. No iron added (default 4);
  - squirt-and-thickness;
  - the handle is a short iron tail with a long wooden handle, like the original.

**Tripods (`OC_FIREPLACE_V5`).**
- The role of the cauldron over the campfire.
- Save: three thin rods of 3,3 m, reduced at the top and arranged on 2 m; chain about 1 m above the fire.
- Improve:
  - the stains are the stained stains 5–6 cm;
  - rope-tipped;
  - hook-link;
  - the boiler is the same as the roaster.

**Fire (`NW_MISC_FIREPLACE_01`).**
- Role: Light and heat of the camp, 90 of the island's locations.
- Save: ring of 14–16 big-grey stones 1,9–2,0 m; hut of 6–7 logs with bark height 0,9 m; corn-red.
- Improve: logs with bark and burnt ends, coals and ash volume, stones crushed.

**The roast (`DT_FIREPLACE_V1`).**
- The role is a coal-fired boiler by the hut.
- Save: an iron bowl with coals on three short legs and an octagonal boiler on top that occupies the upper 2/3 heights.
- Improve:
  - squirting-bowl, with thrust holes;
  - legs - curved stripes;
  - the sleeve is the same as the sleeve, the sleeve of the sleeve.

### What to avoid

Defolts 2, 4, 7, 9 and expected [list](../../../../docs/remaster-defaults.md):
- squirted copper and brass, glossy black cast iron;
- witch cauldron with green glow and bubbles, runes, skulls;
- new flat iron, light edge finishing;
- identical smooth stones, naked, ring of identical bricks;
- cartoon-fire;
- ferment.

## Concept briefs

Briefs - in `~/.local/share/gothic-ai/remaster/city-hearth/briefs/`, according to the template [`brief-concept.txt`](../../../../.agents/skills/remaster/templates/brief-concept.txt). Colors - measurements of the original, number.
