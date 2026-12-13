# Clothing separate from the body: a study

2026-11-08. Research on the new-first-research "rule: this has"never been done in the project.

## Goal

The user wants the hero to have a naked body, and clothes and armor were put on him by separate models: they sat correctly in any animation, and the free parts moved through physics. The armor in the game will be different and each must change the appearance of the hero.

It's not gonna work out like this:
- **Tripo** it gives out one closed shell: the body and clothes are merged in it, there is no body under the clothes ([play-test](../2026-11-hero-body/ingame.md));
- **Gothic** it is arranged the same way: each armor is a whole body with sewn bare hands. Wearing armor replaces the naked body whole, armor slot one.

Here are three parts: how real clothes behave, how other games do it, and what our engine and tools can do. In the end, method, acceptance, and plan.

Sources collected by two intelligence agencies (Codex: engine code and Internet) and checked by me selectively. I read the shader code and MPFB myself.

## Real-world appearance

Numbers are limiters to set up, not the goal. Sources - cards of modern fabrics and products, not medieval samples.

| What | Number |
|---|---|
| cloth, wool 100 % ([Hainsworth Melton](https://www.hainsworth.co.uk/wp-content/uploads/2018/03/Hainsworth-Vivid-Hues-Shade-Card.pdf)) | 340 g² |
| clunky ([Hainsworth Duffle](https://www.hainsworth.co.uk/wp-content/uploads/2018/03/Hainsworth-Duffle-Shade-Card.pdf)) | 590 g² |
| flat-line ([Whaleys](https://www.whaleys-bradford.ltd.uk/price-list/)) | 130–150  270–290 g/m² |
| linen canvas (ibid.) | 495–515 g² |
| strap-cut ([Dromex](https://www.dromex.co.za/wp-content/uploads/2024/05/technical-datasheet-leather-belt.pdf)) | 3,5–4 mm |
| leather-proof ([DE BRUIR](https://debruir.com/products/apron)) | 1,2 mm |
| leather-block ([ArmStreet](https://armstreet.com/store/armoury/archer-bracer-etched-armor-lightweight)) | 3–4 mm |
| step-frequency ([MacDougall, Moore](https://journals.physiology.org/doi/full/10.1152/japplphysiol.00138.2005)) | about 2 Hz |
| center-of-mass vertically ([measurement](https://www.sciencedirect.com/science/article/pii/S016794570300085X)) | 4–5 cm |

How the clothes of the hero behave, in terms of meaning and experience of the studios (Crytek, Ubisoft - below):
- **Almost doesn't move** what fits or is held on the body: shoulders and chest sleeveless, pants above the knee, wrists, shields, boots, belt. It's a clean skin on the bones.
- **Moves** what hangs loose: bottom of shirt, leather valve to the middle of thigh, tail of hair, later cloaks. The free end is delayed behind the body and swings to the stroke of step. The valve does not bend like a fabric: the skin thickness of 1–4 mm swings almost with a plate and beats against the hips.
- How much the hem swings, determine the hardness of the fabric to bend and drapeability, not one density ([experience 12 skirt](https://www.jstage.jst.go.jp/article/clothingresearch/34/1/34_24/_article/-char/en)). Therefore, we select the amplitude from the video of the real thing, and not infer from grams.

## How other projects handle this

**Common skeleton, clothing with separate pouches.** This is standard: the body and every part of clothing have the same bones, the posture is counted once ([Unreal: modular](https://dev.epicgames.com/documentation/en-us/unreal-engine/working-with-modular-characters-in-unreal-engine)). Weight clothing usually receives a transfer from the body.

The trap of carrying scales: the sleeve receives the weight of the torso, the left leg - the right leg, the collar - the jaw. Even improved transfer does not save from crossing in extreme poses ([Epic, 2023](https://www.dgp.toronto.edu/~rinat/projects/RobustSkinWeightsTransfer/preprint.pdf)). So, weights after transfer rule the hands at the joints.

**How to hide a body under clothes.** No one does this automatically, rules are prepared in advance:

| game or engine | Approach |
|---|---|
| Skyrim | body is broken into zones (body, hands, forearms, feet, calves); the armor declares which areas are closed ([NIF](https://baddogskyrim.github.io/BethesdaLibrary/file-formats/nif-files/#niskinpartition), [BodySlide](https://github.com/ousnius/BodySlide-and-Outfit-Studio/wiki/Adding-zaps-to-projects)) |
| Baldur's Gate 3 | mask in the color of the tops and shader cut off the sleeves under the gloves and pants under the boots; reference shells: sleeve and pants - inside, gloves and boots - outside ([BG3](https://docs.baldursgate3.game/index.php?title=Adding_Armour)) |
| Kingdom Come 2 | 16 slots plus body, head, hair and beard - 20 drawing calls. From fit on the fly refused: the body is broken in parts, seams are standardized, the upper layer itself carries visible pieces of the lower ([GDC 2025](https://media.gdcvault.com/gdc2025/Slides/Molnar_Gabor_Dressed_to_Quest.pdf)) |
| Cyberpunk 2077 | the bottom of the clothes is pressed under the top, the pants are tucked into the boots in order of layers ([moddering](https://wiki.redmodding.org/cyberpunk-2077-modding/for-mod-creators-theory/3d-modelling/garment-support-how-does-it-work)) |
| MetaHuman, Mutable |  UV mask removes closed body faces when assembling outfits, not every frame ([MetaHuman](https://dev.epicgames.com/documentation/metahuman/testing-and-configuring-your-parametric-outfit-asset), [Mutable](https://dev.epicgames.com/community/learning/tutorials/DPO8/unreal-engine-mutable-remove-unseen-mesh-parts)) |

**Cost.** Consider drawing calls: each part with the material is a separate challenge.  Epic 3 parts on 50 characters give 150 calls, after merging the bugs when downloading — 50 ([there](https://dev.epicgames.com/documentation/en-us/unreal-engine/working-with-modular-characters-in-unreal-engine)). So, the outfit should be put together in one place with the general satin.

**Tissue physics: two ways.**
- **Spring bones** — for that which swings as a whole: tail, valve, strap. It's cheap, there's an open sample of VRM SpringBone: Verlet per segment, length restoration, return to original orientation, collision capsules ([VRM](https://github.com/vrm-c/vrm-specification/blob/master/specification/VRMC_springBone-1.0/README.md)). Trap - skirts from separate chains: legs pass between them, neighboring chains diverge ([KawaiiPhysics](https://pafuhana1213.github.io/KawaiiPhysics-Portal/en/docs/faq)).
- **Fabric on tops** — for something that changes shape: hem, cloak. It is considered a separate rare physical grid, and the visible one follows it. Each vertex is kept at a distance from the animated position ("max distance",)and the sphere behind the skin ("backstop") does not allow tissue to enter the body ([PhysX](https://nvidiagameworks.github.io/PhysX/3.4/PhysXGuide/Manual/Cloth.html)). Tight clothing Crytek advises to leave on the skin and simulate only loose pieces ([CryEngine](https://www.cryengine.com/docs/static/engines/cryengine-5/categories/23756816/pages/29799532)).

Numbers and traps of fabric:
- Frequency of the solver – 120–300 Hz (PhysX), 90 Hz (Magica). Ubisoft  30 Hz was considered for slow movement and 60 Hz for running ([GDC 2015](https://media.gdcvault.com/gdc2015/presentations/Vaisse_Alexis_Ubisoft%20Cloth%20Simulation.pdf)).
-  Ubisoft 60 % of the price of the fabric is not the simulation itself, but the preparation and transfer of the result to the visible mesh. Transfer to the video card "in the forehead" came out in 20 times slower than the processor.
- After the teleport and abrupt change of animation, the fabric must be dropped explicitly, otherwise it will tear.
- Measurements of "milliseconds per character" for our machines were not found: you will have to measure yourself.

## What we do

### Engine

Code-checked; links in the intelligence report, selectively verified by me.
- **Armor replaces the whole body.** `Npc::setVisualBody` the body is kept naked, and `MdlVisual::setArmor` replaces it with a model of armor and returns the body when removed. Head hangs separately on `BIP01 HEAD`. There are no independent skinned layers in NPC.
- **One model record can store multiple interferences** palette. `ARMOR_PRISONER` it consists of two mixtures with two materials, the naked body `HUM_BODY_NAKED0` - one of the two materials.  16-bit indices, up to 65 535 tops on the meddling.  `models/models.json` Substitute Replaces the Entire Record. So, body and clothes can be collected in one record in advance, without editing the engine.
- **Skinned GLB engine does not load:** loader rejects skin. So the skinned one goes in our model recording format, like in a sample Tripo.
- **Skeleton:**  `HUMANS.MDH` 34 node, engine limit — 96. Up to 4 bones on top, skin on video card. Bones added to the end of the skeleton, animations are not touched (inferior intelligence code, in the game is not verified). There's no spring passage through the bones.
- **Normal bones don't turn** (`shader/materials/vertex_process.glsl`). For the body it is a trifle, and for clothes it is noticeable: a raised valve or a dented hem would be illuminated as hanging. It's a render gap.
- **The fabric of world** already running on Jolt SoftBody: flags, banners and sails in 40 m from the hero ([physics.md](../../../docs/physics.md)).  30 Hz step, by 8 or 16 step, tops fixed fixed. The price in the harbor, where the fabrics are the most: on Mac −8,5 % FPS, on the Ryzen 161 → 143 FPS. The step of "mantle and cloak characters: fixing the weights of the skin, capsules `HitZones`" in terms of physics is already open.
- **Jolt 5.6 character-wise:**  `Skinned` restriction with max distance and backstop and frame-by-frame `SkinVertices`, including hard reset after teleport. It's not connected in our wrapper.  Jolt Limitation: Tissue collides with solids, but not with other tissue and not with itself ([Architecture.md](https://github.com/jrouwe/JoltPhysics/blob/v5.6.0/Docs/Architecture.md#L367-L373)). Therefore, only one layer can be simulated on one part of the body.
- **Capsules of impact zones** are already fitted under the armor and are considered according to the current bones. It's requests, not bodies JoltBut as tissue colliders, they fit. Ragdoll - individual bodies, under armor not fitted.
- **quiver** it is already inferior to the "armor valves": these are CPU-points of armor, not physics.

### MPFB 2 and Blender

MPFB 2.0.18 it is already Mac for the head of the hero (`~/.local/share/gothic-ai/mpfb/`).
- **Body and head are one grid.** The head of the hero is built on the head of MPFB, so the body comes to it without a seam.
- **Clothes MPFB** (MHCLO format) ties each top of clothing to the three tops of the body with weights and shifts. Therefore, clothing follows the shape of the body, and the weight of the bones passes from the body.  `delete_verts` list hides body under clothes.  20 Supplies Clothing, Shoes and Hats and 10 Hairstyles, All Under CC0. Our outfit will be our own, but the format and instrument are the same.
- **MakeClothes built-in MPFB 2:** you model it on top of your body, you tag it with match groups, you check it and you save it to the library ([MPFB](https://static.makehumancommunity.org/mpfb/docs/assets/creating_clothes.html)). Documentation traps: Too wide a removal group gives visible holes in the body, and landing in a resting position does not guarantee landing on a bend.
- **Tail and strap sub-rigs:** extra bones with their own weights, an example — `ponytail01` ([MPFB](https://static.makehumancommunity.org/mpfb/docs/rigging_mesh_assets.html)). They're converging with the spring bones in the engine.
- **Licenses:**  MPFB — GPLv3, body, targets, clothing and rigs from the supply — CC0. You can use the result in the game.
- The MPFB skeleton is not ours. The body should be re-tethered to `HUMANS.MDH`, as in the Tripo sample: put the Gothic skeleton in the body posture and transfer weights.

## Approach

I suggest so.  1–3 is my work in appearance, 4–5 is the engine.

1. **Body.**  MPFB man brought to the proportions of the hero by concept 3. The head is the same head as the MPFB that goes over the head. Body tied to `HUMANS.MDH`. In the game, it becomes the hero's naked body (`HUM_BODY_NAKED0` by changing content).
2. **Clothes.** Each thing is modeled on top of the body in Blender and stored via MakeClothes, the pattern is a concept 3. Convicted clothing - 6 parts: sleeveless, pants, valve belt, wrists, knee pads with shields, boots. Rules of layers - like BG3: sleeve and pants inside the reference shell, wrists, boots and shields outside. The body under the clothes is removed by the `delete_verts` list, the closed layers are removed as well. After the transfer, I rule the weight with my hands on the elbows, knees and in the groin.
3. **Assembling the outfit.** The script collects the body without closed parts and all the clothes in one record model with a common atlas, in the way of the material. Recording replaces armor (`ARMOR_PRISONER.MDM`). The armor slot remains the same as in Gothic, and the engine does not change. Each dress has its own set of things on the same body.
4. **Spring bones** tail-valve. Bones are added to the end of the skeleton, after 34 nodes Gothic. A separate passage after the pose considers them on the model of VRM SpringBone and repels the hips from the capsules from the hips `HitZones`. This is a mid-size engine job.
5. **Fabric on the character** for hem and future cloaks: Jolt `Skinned` with max distance and backstop, rare physical mesh, `HitZones` capsules, reset after teleport. The volume is large, and this is an open step in the physics plan. It is worth starting when the first cloak appears, and not for the hem of the sleeveless: the hem in Gothic is short.

There are two things going on:
- **Normal skin** I have to turn the bones, the shader, my;
- **Individual slots** for helmets, gloves and boots, it's a game changer, not a dress. It is decided by the user, and with it you need to assemble outfits directly in the engine. Until you ask for it, you only need one slot.

## Acceptance

The user receives the clips "original | our" from the test bench [`hero-body.bench`](../../../scripts/bench/hero-body.bench), supplemented by poses. Stop frame movement is not accepted. I need clips:
- walking, running, turning, stopping;
- jump;
- single-handed strike, rollover;
- bow: tension, hands up;
- stalling.

Restrictions:
- the body does not penetrate through clothing anywhere. This is checked and automatically: the body points should not go beyond the shell of clothing in any frame of these clips;
- there are no holes in the body at the boundaries of distant areas;
- the valve and tail are delayed and calmed by the 1–2 step after stopping, do not shake or fly away after teleporting;
- the price of a frame with a dressed hero on Mac and Ryzen on `perf.sh` is no worse than a naked hero more than on 0,5 ms. This is my estimate, it will be clarified by the first measurement.

## Plan

1. **User decision:** clothing separate from the body, Blender with MPFB, one armor slot with assembly in the preparation of content.
2. **Body pilot:** the hero's naked body in the game, clips from the test bench. Done 2026-11-08 — [report](../2026-11-hero-body/naked-body.md).
3. **Pilot outfit:** hard-core clothing from 6 parts, assembled in `ARMOR_PRISONER`, clips next to the original.
4. **Spring bones** for the tail and valve - the problem in the engine according to my description. According to the rules of the route, this is `logic` for the performer from the pool Claude.
5. **Normal skin** — my shader edit.
6. **Fabric on the character**  Jolt - when it comes to the cloaks.

Tripo it remains what the project rule allows: the standard of head shape. The body from Tripo was a breakdown of the species and it doesn't go that way.
