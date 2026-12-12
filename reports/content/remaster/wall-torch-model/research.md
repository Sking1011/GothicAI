# Model of wall torch and heat of the head: a study (14.11.2026)

 13.11.2026 user comments after the fire was turned on: "The fire looks cool, but the torch itself looks bad because it’s still the 2002 torch of the year with an attempt to make a beautiful fire. You need to look at modern models of torches, perhaps, to generate some good model to take and see how to make a quality flame of the torch, so that there is heat of the head".

Fire, light and soot — [note-up](../wall-torch/README.md). Here is the thing and how the flame sits on it. Original concept – [intent.md](intent.md), execution — [concept.md](concept.md).

Tags: **[Source]** from source (list below), **[Inference]** from output or score.

## Goal

- On a day with 1–3 m, the torch is read by hand-made thing: hewn wood, wrought iron, charred end.
- At night, the burning part smolders itself, and the flame engulfs it, and does not stand on the end.
- The thing remains the torch of Gothic: a thick oblique club with an iron belt ([save-list](intent.md#preservation-checklist)).
- One model for all 145 seats; the price of 50 torches of the temple does not break the frame.

## Standard: a real torch

- **Design.** Wooden stick, one end wrapped in material soaked in fuel [Source 1]. Word torch - from the old French "twisted packet dipped in wax" [Source 1]. The winding is a bakla, a hemp rope, jute, a rough fabric; fuel - lard, tar, boil, wax; fastener -- wire, brace, cord [Source 2][Source 3][Source 4]. Dry fabric without impregnation is simply charred and crumbled [Source 5].
- **Burning time.** The hand torch 10–30 min, torches in human height - hours [Source 2]. Wax torch 60 burn 90 min [Source 6].
- **Slope.** Torch held under 45–60° from themselves, so that the burning drops fall past [Source 5]. The original 24° vertical, end of wall: drops fall past wall and holder [Inference].
- **cresset.** Metal bowl or basket on a pole or on a wall; butter, boil, rope in rosefoli. The chairs on the walls of Italian palaces were the first street lighting [Source 7].
- **Mole.** The resinous pine burns itself, without winding: a smoked yellow flame, with snails of bacon [Inference]. So read the club of the original, which has no fabric or basket.
- **How the head burns** [Inference]:
  - the flame is kept on the entire surface of the fuel, not on the end: the base of the flame is as wide as the head and begins on its sides;
  - the head itself is visible in the lower part of the flame with a dark core: the flame layer in front of it is thin and almost transparent (the flame passes 80–93 % of the background, [note-up](../wall-torch/README.md#the-standard-what-it-looks-like-in-life));
  - charred surface smoldering: dim red on the faces (about 700 °C), orange in the depth of cracks about (the edges 1000 °C). The same numbers are already in the engine at the coals of the hearth (`emberColour`);
  - heat does not blink like flames: it slowly stains and flares up with the movement of air.
- **Flame numbers for thick head** [Inference]. The original has a burning end of 12–13 cm, and the fire effect was considered for the 7 cm:
  - "puffiness" f ≈ 1,5·D^−½: 4,3–4,9 Hz instead of 5,5–7 Hz;
  - heskestad flame height at 3–5 kW - 25–33 cm, as it is now: a thick head gives a wider, rather than a higher flame.

## How other projects handle this

**Models.** Free torch models on Sketchfab - I watched a preview of eight [Source 8]:
- common image - a wooden pole, tapering down, an iron basket or a crown of cogs at the top, a bracket with a ring of a wall. The original denture belt – simplification of the same crown [Inference];
- 1–8 thousands of triangles, one set of PBR textures 1–2K;
- the head with charred winding and heat was not shown by any: free models have a burning part - an empty basket.

**The heat and flames on the model:**
- burning tree – mask of glow on the material and noise on top of it, so that the heat "breathes" [Source 9][Source 10];
- heat is set in two quantities: heating gives brightness, temperature - color on the scale of the black body [Source 11];
- the flame that should sit on the object is emitted from its surface (dots taken from the model) or held with a tape, rather than putting a sprit next to it [Source 12][Source 13];
- very small and very bright luminous material makes noise if the light of the scene is counted from it [Source 14]. We have a glow model scene does not light up: the lamp shines.

## Finished models

| Location | Findings | Conclusion |
|---|---|---|
| Poly Haven, CC0 | 522 model, no torch: only lamps, lanterns, gas burners [Source 15] | nothing |
| Sketchfab, CC0 | one `Dungeon Wall Torch`, 604 triangle, without materials [Source 8] | crudely |
| Sketchfab, CC-BY | `Medieval Wall Torch` (Kigha, 1748), `Torch` (DivyeSh.PanchAl, 1492), `Black Iron Torch` (Dr_Kryzel, 3868), `Medieval Sconce` (cedeon, 17 852) others [Source 8] | require the indication of the author; all with a basket, the form is not original; level-sample |
| OpenGameArt, CC0 | `wall torch`: OBJ textureless [Source 16] | crudely |
| ShareTextures, CC0 | fire and fire, not a wall torch [Source 17] | wrong |
| CGTrader | `Gothic Wall Torch 01` free, but the license Royalty Free No AIno CC0 [Source 18] | don't take |

There is no ready-made model: free - rough, good - someone else's form and under a license with attribution. **Generator 3D** (TRELLIS, Hunyuan) the project is closed to everything except the furniture of the city and the head of the hero. The torch does not need it: the shape is simple, and the generator gives a fused grid without zones on which you can not mark the heat. The model is built in Blender on the concept, like a barrel and a gun.

## Current implementation in code

| Need to | There is | Location |
|---|---|---|
| The original model in one place instead of the original | yes: The layer removes the original vob and puts its own mix with the same rotation matrix | `vobs.d`: `remove`, `add` `kind: mesh`, `rotation` |
| The model in all 145 locations | yes: A visual name in the index of your meds | `meshes/meshes.json` |
| Glowing of the model |  `"emissive"` 0–1 in `materials.json`, mask alpha card ORM; smoldering texel turns black in albedo and glows with the color of heat | `main.frag`, `common.glsl` (`emberColour`, `EmissiveMeshPeak`) |
| The heat "breathes" | yes, slowly: 20–40 spots in seconds, from 0,55 to 1. On the head of 12 see it's almost a common breath | `main.frag` `emberBreath` |
| Heat in the stroke of flame | no: the glow does not read the `flicker` signal emitter | — |
| Flames on the surface of the head | particle from a sphere or circle of a given radius; from the point of the model, no | `C_PARTICLEFX` `shpType_S`, `pfxbucket.cpp` |
| The flame before the head is thin | yes: soft particles quench the sprite at the surface behind it, full force in 15 cm | `main.frag` `softParticle` |
| The light on the torch itself | yes: Layer lamp stands at the head and lights the baton | `vobs.d` `light` |
| Model loader | read `POSITION`, `NORMAL`, `TEXCOORD_0`; top-colour | [`own-content-meshes.md`](../../../../docs/own-content-meshes.md) |

There are no gaps that prevent you from starting. Heat in the stroke of flame - a possible revision of the engine, if a slow breath on the head is read inanimate.

## Approach

1. **Design and concept** — [intent.md](intent.md), three options for burning part in [concept.md](concept.md): resin, winding, basket. The user selects.
2. **Model** — Blender,  `blender-3d`: original substrate mesh, its parts (club, two belts, pin, burning part), up to 3000 triangles vs. 134 in the original.
3. **Materials** — atlas 1024²: color, normal, ORM. In alpha ORM - heat mask: cracks and edges of the charred part. `"emissive"` snatching up at night and day in the shadows.
4. **Flame on the head** — editing of the `OWN_TORCH_FLAME` effect and layer:
   - the base of the flame cards falls on the sides of the burning part;
   - new issuer of "head-to-head languages": small cards of the same atlas are born on the surface of the head and rise to 10–20 cm;
   -  `flicker` — 4,5 Hz frequency under the thick head;
   - lamp, sparks, drops and soot are rearranged under a new head.
5. **Testing** — the Red "Lantern layer" changes one torch. Rollout on 145 - by name, after acceptance and with the rolling of the fire.

## Acceptance

View decides the user, numbers - fences.

- **Concept:** reviewer on the save list, then selecting the user from the options.
- **Couples "'original | is" ours' at noon** "red Lantern:" 1 m front and side, 3 m. Watch: silhouette of a baton, belt, pin, whether a tree and forging are readable.
- **Clips at night**  1 and 3 m, next to the current view:
  - the head smoldering and visible by a dark core at the base of the flame;
  - there is no gap between the head and the flame and there is no sharp line of intersection;
  - the heat does not flash with a strobescope and does not look orange paint.
- **A scene in the shadows during the day:** heat is visible in cracks, but does not glow with a spot.
- **Second place** before rolling: stone wall of Xardas Tower.
- **Fences:** to the 3000 triangles; size and reference point as the original;  23 price of tower torches - within the limits recorded in the [note-mark](../wall-torch/README.md#acceptance).

## Sources

1. Wikipedia, Torch — https://en.wikipedia.org/wiki/Torch
2. Outdoors Codidact, How to make a traditional torch — https://outdoors.codidact.com/posts/49107
3. Straight Dope, What is torch pitch made from — https://boards.straightdope.com/t/what-is-torch-pitch-made-from/755751
4. Bushcraft UK, Old fashioned burning torches — https://bushcraftuk.com/community/threads/old-fashioned-burning-torches.32031/post-417735
5. Art of Manliness, How to make a torch — https://beta.artofmanliness.com/skills/outdoor-survival/how-to-make-a-torch-an-illustrated-guide
6. Celtic WebMerchant, Wax torch — https://www.celticwebmerchant.co.uk/wax-torch.html
7. Wikipedia, Cresset — https://en.wikipedia.org/wiki/Cresset
8. Sketchfab, search for downloadable models with CC0 licenses and CC-BY (API `v3/search`), 13.11.2026 — https://sketchfab.com/search?q=torch&type=models
9. 80 Level, Creating a campfire VFX in UE4 — https://80.lv/articles/creating-a-campfire-vfx-in-ue4
10. Epic Developer Community, Creating a Burning Wood Material — https://forums.unrealengine.com/t/610343
11. Unity, Real-time fluid simulation in Ignitement — https://unity.com/en/blog/real-time-fluid-simulation-fire-vfx-ignitement-breakdown
12. Skulmovski Studio, Realistic Fire VFX: burn masks and point cache — https://forums.unrealengine.com/t/skulmovski-studio-realistic-fire-vfx-burn-masks-point-cache-urp/2736198
13. Gyltefors, One Soul, part 5: staff-band — https://gyltefors.artstation.com/blog/0qZ6/one-soul-part-5
14. Epic, Using the emissive material input — https://dev.epicgames.com/documentation/unreal-engine/using-the-emissive-material-input-in-unreal-engine
15. Poly Haven, model (API `assets?t=models`), 13.11.2026 — https://polyhaven.com/models
16. OpenGameArt, wall torch — https://opengameart.org/content/wall-torch
17. ShareTextures, brazier — https://www.sharetextures.com/models/equipments/brazier-2
18. CGTrader, Gothic Wall Torch 01 — https://cgtrader.com/3d-model/gothic-wall-torch-01
