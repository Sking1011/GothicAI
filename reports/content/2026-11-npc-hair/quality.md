# Why hair looks bad and what hair technology is there

2026-11-10. Users rejected the look of the hairstyle on [step 2](cards.md#in-game) and [glare](README.md#34-steps-how-to-do-it): "looks like a sticker over textures". This is the second failure in hair after the eyebrows, so according to the [`AGENTS.md`](../../../AGENTS.md) rule, no selection is further, but analysis of the cause and review. Code's not here.

## What's wrong with the footage

![Top threshold 0,5, bottom hash](cards-3a-ingame.jpg)

| What do you see | Reason |
|---|---|
| Head – "boards" or straw: stripes with the same pattern | The atlas is scripted, not removed from the hairstyle. The strand in it is a tape of 0,3 mm (4 pixel of the beam) of one width and contrast, in a beam of dozens of tapes. Studios have a bunch of hundreds of hairs of different density. There are eight beams, and the base of the 132 strips takes three of them: the pattern is repeated 44 times |
| The stripes lie tiles, cross-cross, with straight ends | Cards are spread out on one measured surface: the base side by side, curls over at an angle. No volume: all layers within a few millimeters |
| The hair glows exactly like a painted hat | No self-shading. This is the main thing: in real hair, the upper strands are light, and in between them it is dark. A glare without shadows makes the cap only brighter |
| The hair in front ends with a cut on the forehead | No transition from skin to hair: the skin under the hair is not colored in roots, there are no short rare hairs on the edge |
| The form reads with a helmet | Normal cards are taken from a smooth shell, the color is even from the root to the tip |

Conclusion: card technology has nothing to do with it, most games are made on it. Bad content: cards without hairstyle source and no shadows. But there is a ceiling to this path: good cards are the artist’s handmade work for each hairstyle, and we need hundreds of faces with automatic weapons.

## What the practice says

- **Shadows are more important than glare.** MachineGames pro Indiana Jones: "Good self-shading is necessary", the ways R and TT model Marschner brightly-coloured ([report SIGGRAPH 2025](https://www.advances.realtimerendering.com/s2025/content/Strand%20Hair%20in%20IJGC%20-%20Final%20Slides%20(Post-Conference).pdf)). I wrote it Karis ([shader](README.md#shadows-and-self-shading)). We made a glare before shadows.
- **Self-shading can be baked.** In Indiana Jones, opacity maps and voxels were rejected, and visibility is considered ray tracing in advance and stored in the tops of strands (the same report). It works without shadow maps, that is, on the Mac.
- **Cards are made from hairstyles with strands.** The order of the studios: hairstyle curves → bake bundles in the satin (alpha, depth, number of strands, root, flow) → spread the cards in layers → hat with the texture of hair under them ([80.lv, XGen](https://80.lv/articles/3d-artist-shared-maya-xgen-to-hair-cards-workflow), [80.lv, tail](https://80.lv/articles/creating-a-ponytail-hairstyle-with-maya-xgen-unreal-engine/)). We missed the first step.
- **The rows are taking two steps away.** MachineGames people refused cards: you do not need to make an atlas and spread out cards, the artist lays the curves themselves. The cards were left in two corpses and animals.

## As done in games and in Unreal

| Game | Hair | Figures |
|---|---|---|
| The Witcher 3 (2015, REDengine) | by default - polygons with a transparent texture, that is, cards; strands - optional HairWorks from NVIDIA on the DX11 tessellation, with its MSAA on the hair | Geralt: average 30 thousand strands, close to 115 thousand, beard about 6 thousand.; minus 10–20 frames per second on 2015 maps of the year ([NVIDIA](https://www.nvidia.com/en-us/geforce/news/the-witcher-3-wild-hunt-graphics-performance-and-tweaking-guide/)) |
| Baldur's Gate 3 (2023) | card ([wiki modding](https://wiki.bg3.community/Tutorials/Visual/Creating-A-Hair-Mod/Creating-Hair-Mesh-Blender)) | bundles of 3–5 cards "shelash", layers from dense to rare |
| Dragon Age: The Veilguard (2024, Frostbite) | strand; on weak PCs and Series S cards | 50 thousands of strands, 8 hairstyles for 3 ms at 60 frames |
| Indiana Jones (2024, idTech) | all people have cards, all animals have cards | up to 65 thousand strands, 1,6–2,4 ms |
| remake Gothic (2026, UE 5.4.3) | I didn’t find it: neither the studio nor the analysis of the technique ([PCGH](https://www.pcgameshardware.de/Gothic-Remake-Spiel-73829/Specials/Release-Review-Prozessor-Grafikkarten-Benchmarks-Linux-1540130/2/)) about hair do not write | — |

**Unreal Engine** ([documentation](https://dev.epicgames.com/documentation/unreal-engine/hair-rendering-and-simulation-in-unreal-engine), [price](https://dev.epicgames.com/documentation/unreal-engine/groom-scalability-and-performance-with-unreal-engine)):
- hairstyle is made strands outside the engine (XGen, Houdini, Blender) and imported as Groom; it's the source for everything else;
- each level of detail has its own kind of geometry: strands, cards or a net-cap. Cards make a strand built-in generator;
- strands are drawn in a separate passage with 4 samples of MSAA per pixel, light is the Marschner model in simplification Karis; shadows - voxelization of hairstyle (Voxel 0,3 pixel), for important lamps - depth maps of opacity;
- motion - simulation of guide strands (5–10 % of all) in Niagara, the rest interpolated; hairstyle tied to the scalp;
-  MetaHuman ([table](https://dev.epicgames.com/documentation/metahuman/platform-support-and-lod-specifications-for-metahumans)): strands only at two close levels, 50 and 25 thousand strands, beard 10 and 5 thousand.; cards – from 30 thousand to 1,5 thousand vertices; beyond the cap in 500–100 tops. **On Mac - only cards**, there's no Epic locks in there.

What follows for us is that everyone who shows the hair big is doing strands of hair, and cards and a hat are obtained from it for weak machines and long-range plans. Source: strands, not cards.

## Technology

| Technology | Location | Price and limits |
|---|---|---|
| Texture hat | original Gothic, Long-range Detail Levels MetaHuman | cheaply; flat-footed |
| Cards | play-off;  Veilguard backup mode on weak PCs and Series S | quality equals quality of hairstyle source and layout; manual |
| Shells (shell) | short fur, stubble, typewriter haircut | short-term |
| Stand, rasterizer in compute | Frostbite: Veilguard, 50 thousands of strands per character, 8 hairstyles for 3 ms 60 frames and 6,5 ms at 30, memory 128 MB and more 300–600 MB ([EA](https://www.ea.com/technology/news/strand-hair-dragon-age-the-veilguard)). idTech: Indiana Jones, up to 65 thousand strands (32 thousand on weak), no more than 2 million segments in the frame, 1,6–2,4 ms on consoles | better; your rasterizer, visibility buffer, months of engine operation |
| Straits from hair nets | [Bhokare etc. 2024](https://www.cemyuksel.com/research/hairmesh_rendering): 100 characterize 100 thousand strands 2 pr 4090 | need MSAA 8×; hairnets patented |
| TressFX (AMD) | open source code MIT, the latest commit 2023 | DX12/Vulkan, pixel-list transparency |
| Gaussian hair | research | they are not illuminated by our light, we need a separate render; play-off |

Content tools:

| Tool | What it does | Availability |
|---|---|---|
|  Blender hair curves and geometry nodes | hairstyle strands: interpolation on the guides, bundles, curls, noise | free of charge Blender |
| [DiffLocks](https://difflocks.is.tue.mpg.de/) (CVPR 2025) | 100 thousands of strands of one picture | open source code, [license](https://difflocks.is.tue.mpg.de/license.html) for academic research only |
| [Im2Haircut](https://im2haircut.is.tue.mpg.de) (ICCV 2025), HairStep | one-piece | code is open, license is not specified or own |
| [Perm](https://github.com/c-he/perm) (ICLR 2025) | parametric | MIT; picture fit |
| [Strands2Cards](https://kenji-tojo.github.io/publications/strns2cards) (SIGGRAPH Asia 2025) | scatter-cards; 342 hairstyles go on M3 Pro with 30 frames |  GitHub code, no license specified |
| DiffHairCard (TOG 2025) | same, optimization | I didn't find any code |
|  Bystedt kit for Blender | card-curves and card-baking | free of charge, the license must be checked |

The licenses of repositories are verified through GitHub 2026-11-10.

## Our engine's capabilities

Detailedly, in [shader](README.md#3-our-engines-capabilities). Choice is important:
- delayed light with lamps, hashed alpha under TAA and hair glare are already there; the direction of the strand is taken from the `v` texture, for the strand tape it is ready;
- compute-shaders are (61), with 32-bit atomic operations (VSM); 64-bit-and-bit MSAA no;
-  Mac VSM is turned off, M1 Pro is weaker than 3080 at times: there is only good that does not require its shadow maps;
- head parts are rigid primitives with morph goals, hairstyle is tied to the bone of the head.

## Options

The common first step is for everyone: **hair-strand Blender** is the source of truth, 30–60 thousand curves are built on the measured surface of the hairstyle and its flow. Its render in Cycles is the standard by which the user takes the very appearance of hair to the engine.

**And. Hairstyle cards.** Atlas bundles are baked from real strands, cards are built by groups of strands, not on the surface. Self-shading is baked by tracing into a map or top, under the hair - a hat with the texture of the roots. Engine: Only reading baked shadow. Works on Mac. Risk: Automatic card layout is the part that has already gone bad;  Strands2Cards without a license.

**B. Ribbon in the game.** Each strand is a tape turned to the camera, in a common G buffer. The tape is not thinner than a pixel, and its coating is equal to the real thickness divided by a pixel: it is the same hashed alpha under the pixel TAA. Blick's already written. Self-shading baked into the tops by tracing. Levels of detail – like in Indiana Jones: strands randomly, in the distance takes the beginning of the list, strands thicker. Engine: a new kind of peaks and shader branch. Price not measured: 30 thousand strands in 16 segments – about a million triangles per head near. For Mac and long-range NPC, less strands or cap.

**V. Run your rasterizer** (as Frostbite and idTech). Best anti-aliasing, but it's a new subsystem for months and not for the first time M1. I'm not suggesting it.

## What do I suggest

Hairstyle strands and variant B on the head of the hero. Arguments:
- the atlas and card layout are missing, two places where we got it wrong twice;
- strands are easier to build automatically than good cards: the surface of the hairstyle we already measure, and the methods of "hairstyle by picture" give it out strands;
- glitter, hash and TAA are reused;
- if the price of the tapes is high, the same hairstyle goes in variant A.

Steps, each ends in a picture:
1. Hairstyle 3a hero strands in Blender and render in Cycles next to the concept. Accepting the type of hair to the engine.
2. Baked self-shading and tapes in the game: clips at three lights next to the render Cycles.
3. Measurement of `scripts/perf.sh face` on Ryzen and Mac, levels of detail, hat in the distance.
4. Beard and hairline in the same way; automatic hairstyle on the concept for NPC.

Reception - the user's eye on clips; limits - the price of the frame and the flicker of [shader notes](README.md#acceptance).

## Not checked

- The price of tapes in our G buffer and the look of thin tapes under our TAA: this will show a step 2.
-  DiffLocks and Neighbors licenses do not allow direct play; automatic hairstyle on the concept, perhaps, will be its own: the flow of hair from the concept and model of the generator.
- How to make hair in the remake Gothic 2026 year, could not be found: sources are not available.
