# Smoke from pipes, fires and fires in real time: the techniques of VFX (2010–2026) and how not to get "invisible" or "dense pancake" smoke

Researcher's notes. The goal is a catalog of techniques, parameter ranges and acceptance practices applicable to the 2002 engine particle system of the year (sprites facing the camera, size/color/alpha from beginning to end of life, animated textures, alpha mixing or additive). Where reception requires shader or engine support, this is noted. Estimates without source are marked "(estimation)".

Designations: "sprite" = billboard-quad facing the camera; "flipbook" = SubUV/staffing-board; "erosion" = alpha erosion.

---

## Two classic mistakes: smoke not visible against the sky / smoke reads like a tight pancake or billboard pole

### Takeaway
Both errors are about **tone and density**, not about particle count. Invisibility in the sky is too small a difference in the tone of smoke and the sky (light or additive smoke in the light sky), dense pancake is a high alpha of each sprit, many overlaps, the same sprites without erosion and without growth. In the same thread about the smoke fashion for The Witcher 3, players call both errors: vanilla smoke "was it always this bad and"reinforced mod too "dense, doesn't dissolve in the sky like a nuclear plant.".

### Cited Findings
- The color and tone of smoke do not belong to the smoke itself, they are given by light. On a dark background (light falls sideways/front), the smoke looks **blue**: particles scatter blue stronger than red; the same smoke is visible in the bright sky as **lumen** and looks like **orange/yellow** (blue scattered to the sides); smoke rising from a dark forest into a bright sky can "pass" from one color to another. Large droplets lose this property, and the smoke looks white — [Gurney, "What Color is it Smoke"? (by Minnarth)](https://gurneyjourney.blogspot.com/2012/12/what-color-is-smoke.html)
- Sources on painting/photo agree on the rule: the smoke is darker in a bright sky and lighter in a dark or cloudy background; smoke against the sun is lighter and clearer (Leonardo: smoke between "the sun and the eye is" lighter and more transparent than any other in the landscape) – [search-sum; Da Vinci Notebooks](https://interconnected.org/more/davinci/570.html) (page did not open, quote from the search snippet)
- Unity in the documentation of standard particle shaders, the **Subtractive** mode ("blackens the background") is directly related to steam and smoke, Additive - to glow — [Unity Manual: Standard Particle Shaders](https://docs.unity.cn/Manual/shader-StandardParticleShaders.html)
- The "Alternative Chimney Smoke"fashion line for The Witcher 3: and the author made a smoke called "punchy", raised the maximum of particles, replaced textures, removed low LOD and increased the range of higher LOD; 5 variants (sharper, smooth, mix, puffy, dark and oily). Commentary on the Vanilla: "was it always this bad?". Fashion criticism: smoke looks unnatural, **non-dissolving**, too dense - "Like a nuclear plant"; another player: smoke appeared over open fires for cooking, and the distant fires became like fire; the question "is whether random density is possible" — [CDPR forums, Alternative Chimney Smoke](https://forums.cdprojektred.com/forum/en/the-witcher-series/the-witcher-3-wild-hunt/mod-discussions/8259220-mod-compilation-alternative-chimney-smoke)
- Typical errors of readability of effects: there is no focal point, the foreground and background merge in medium tones, additive layers are folded into a "light" (luminance wash) — [Ground Zero, "Readable chaos"](https://studios-groundzero.pages.dev/journal/readable-chaos) (studio blog, low-weight source; snippet)
- Particle layers are needed for depth ("several layers of particles are often used to provide visual depth complexity"), but every layer is overdraw; one sprit can eat a "whole screen" of a redraw — [GPU Gems 3, slur. 23, High-Speed, Off-Screen Particles](https://developer.nvidia.com/gpugems/gpugems3/part-iv-image-effects/chapter-23-high-speed-screen-particles)
- Unity oo 6-way smoke: the effect remains flat, it is advised for background / decorative smokes, steam, explosions, and depth to add volumetric effects — [Unity Blog, 6-way lighting](https://unity.com/blog/engine-platform/realistic-smoke-with-6-way-lighting-in-vfx-graph)

### Inferences
- Against "Invisibility in the"Sky: Smoke should differ from the **pitchedly** sky, not just in alpha. During the day, the smoke visible to the light should be **darker** of the (sky grey-brown, not white); on the background of a dark slope / forest - lighter and colder. So one fixed color of particles doesn't fit all backgrounds; the stock is given by a dark component at the base of the plume and a light edge.
- Additive smoke in the light sky disappears by definition (it can only brighten). For smoke, the usual alpha mixing; additive - only for sparks and glows at the fire itself. Darkening layer (Multiply/Subtractive) – a way to make smoke readable in a bright sky if the engine gives this mode (ZenGin/OpenGothic has a MUL mode – check how it is implemented).
- Against "pancake: only the **low-lying** plume at the mouth of the pipe should be dense (the first 10–20% of life); the alpha of each sprit is small, and the plume is read by overlapping the 3–8 of the translucent sprites, not by one opaque (estimate). The plume should expand and pale with height - then it "dissolves in the sky" rather than breaking off.
- Random density between pipes (different ppsValue/alpha on different houses) is a cheap way to remove the "same pillars" that players have asked for Witcher 3.
- Fire/fireplace in the open air and trumpet - different effects: transfer "of pipe" smoke to the kitchen bonfires turns them at a distance into a fire (complaint from the same branch).

### Gaps
- No source with the numerical criterion of minimum smoke "contrast and sky for example, the" difference (in brightness in percentage was found); it's still an eye-catching thing.
- Leonardo's page and summary of "darker in bright sky" are taken from search results, full texts were not opened.

---

## Sprite and texture: flipbook as it is made, erosion, edges, illuminated maps (normal / six-way)

### Takeaway
Industry standard – flipbook 8×8 (64 frame) from simulation Houdini/EmberGen/FumeFX; the frame resolution is low (256 px on 2K atlas), so studios save frames (motion vectors) or reuse one texture through repainting and lighting. The hard edges give alpha without a smooth ramp 0→1 and Masked mode instead of Translucent. The "lit" smokes are made through six-way lightmaps, not through normal maps: normal for smoke looks bad when changing the time of day.

### Cited Findings
- Skull & Bones (Ubisoft, Mederic, former VFX Tech Director, 2018): Animated textures — **8×8 = 64 atlas of 2K×2K (≈256×256 per frame)**; lighting masks – 1K, 8×8 on **128×128** per frame; the pyro renderings from **Houdini**; totality of textures of the entire set — **8.06 MB**. Motivation: "Animated texture shows 1/64 resolutions at every moment", so the texture is not put color and normals, but **lighting**, and the color is set with a small ramp texture — [Skull & Bones, Real Time VFX](https://realtimevfx.com/t/smoke-lighting-and-texture-re-usability-in-skull-bones/5339)
- Ibid.: albedo-rump — **16×16 DXT1**; the artists change the shades of gray in Photoshop, and the smoke tone changes throughout the game at once, maintaining the unity of color when several animated textures are mixed in one effect;  128×16 (BC7) emission ramp, the R channel of the animated mask shifts the smoke/fire "balance" — [Skull & Bones](https://realtimevfx.com/t/smoke-lighting-and-texture-re-usability-in-skull-bones/5339)
- atlas 2048² with 64 personnel (8×8) gives **256 px framed**; Houdini  EmberGen exports flipbook with baked light (emissive + transparency) to billboard's UE5 — [Loronso, "Creating optimized, convincing explosions for UE5"](https://loronsodev.github.io/posts/explosion-fx)
- EmberGen exports flipbook/sprite lists (EXR, PNG, TGA) and is able to loop simulations (parameters First/Second Interval, Static/Dynamic Blend) — [JangaFX EmberGen](https://jangafx.com/software/embergen); there was a bug: in the sightport cycle seamless, and in the exported flipbook – no (shift per frame) — [JangaFX forum](https://forums.jangafx.com/t/embergen-seamless-looping-not-working/544)
- Klemen Lozar, frame blending  motion vectors: an example is SubUV 8×8 (64 frame ≈ **2 with with 30 fps**); with motion vectors, the effect can be stretched "**more than 10 times** at the same perceived frame rate"; the fewer the staff, the more distortion is needed. Vectors – from the pass speed FumeFX (+ Twixtor for screen vectors), the texture of vectors is reduced (512 for the baseline 4096), **compressively sRGB**. Price: two samples SubUVeach with a sample of the texture of the vectors, plus lerp — "shader complexity and texture memory" — [Klemen Lozar, Frame Blending with Motion Vectors](https://klemenlozar.com/frame-blending-with-motion-vectors/)
-  motion-vector Blending Limit: Big changes between neighboring frames still yield artifacts — [Real Time VFX, Motion Vectors thread](https://realtimevfx.com/t/motion-vectors-for-animated-textures-how-do-you-generate-them/575?page=2); commercial vector generator TFlow (Unity/Unreal) — [TFlow](https://realtimevfx.com/t/tflow-motion-vector-generator/18214)
- Unity:  flipbook **Simple** mode shows frames one at a time, **Blended** mixes adjacent frames for smoothness — [Unity Standard Particle Shaders](https://docs.unity.cn/Manual/shader-StandardParticleShaders.html)
- **Alpha erosion** (Black Point Fade, Alpha Dissolve, Alpha Min/Max Scale) — "scaling alpha texture levels to make alpha look edible" — [Realtime VFX Dictionary](https://www.tech-artists.org/t/the-realtime-vfx-dictionary/3417)
- Why erosion is hard: erosion is out "of range on the" solid white alpha plateau; treatment - a more even ramp 0→1 in alpha; softer alpha reduced the ragged edges — [EStampes sketch, Real Time VFX](https://realtimevfx.com/t/estampes-sketch-15-wip/5388)
-  flipbook hard black edge in UE: Probable cause is **Masked** material, not Translucent (binary slice) — [Unreal forums](https://forums.unrealengine.com/t/hard-edge-in-smoke-explosion-flipbook/589509)
- Step alpha from superimposed sprites with decreasing alpha + Gaussian blur and manual softening of edges — [Overwatch Pharah rocket study, Real Time VFX](https://realtimevfx.com/t/overwatch-fx-pharah-rocket-study/758)
- Six-way lighting (Unity, Mathieu Muller, 20.01.2023): six lighting cards (top, bottom, left, right, front, rear relative to the camera) packed into two RGBA textures; alpha texture A is transparent, alpha B is free (emission mask). Gives inner shadows and **rim light counterlight**. Normals and fully baked colors, according to Unity, lose in realism or flexibility. The cost is "comparable to a regular illuminated sprite". Card sources: HDA for Houdini (VFXToolbox),  Blender addon, **"Six point"** option in EmberGen (officially not supported – light intensity is not controlled, manual editing is required) — [Unity Blog](https://unity.com/blog/engine-platform/realistic-smoke-with-6-way-lighting-in-vfx-graph)
- Six-way  Skull & Bones: The mask only stores top/left/right/low (touching to the camera), front and back **approximate in the shader**; it is impossible to pack the top and bottom in one channel - these are shadows, not normals, the shadow on one side does not predict the other — [Skull & Bones](https://realtimevfx.com/t/smoke-lighting-and-texture-re-usability-in-skull-bones/5339)
- Unity six-way he is currently working in URP and in HDRP;  light probes, APV, ambient probe and dynamic sources; smoke is considered purely diffuse (reflection probes is not affected by the smoke) — [Unity docs, Six-way lighting](https://docs.unity3d.com/Packages/com.unity.visualeffectgraph@17.6/manual/six-way-lighting.html)
- In Killzone Shadow Fall, smoke was illuminated "from multiple directions" and collected into textures to obtain a volume of [recapitulation of slides in a secondary blog](https://fxrnd.tistory.com/32) (secondary source); Houdini used for smoke and dust textures — [SideFX, Killzone Shadow Fall](https://www.sidefx.com/community/killzone-shadowfall/)

### Inferences
- For pipe smoke in the engine without frame blending, flipbook is not a mandatory path: a flipbook frame without blending "clicks" with a small FPS animation. Cheaper 2–4 **static** sprites soft miscloud options + random turn + size growth (estimate). Flipbook it makes sense if it contains **erosion** (frames are gradually "eating out"), i.e. the animated texture is played once in the lifetime of the particle.
- If the engine can only linear alpha start→end, bends around the "rising → plateau → attenuation" and erosion can be baked in the stainless glass continuous flipbook (the first frames are pale, the last are torn and thin,)synchronizing its duration with the life of the particle (estimation).
- Edge: The alpha texture must extend to 0 **long** to the edge of the quad (10–15% stock at the edge) and not have a solid white plateau; the silhouette of the cloud is incorrect, without a circle (estimation, consistent with the findings about the plateau and the Masked).
- Six-way/"illuminated" maps require shader (mixing cards in the direction of light); for the 2002 engine of the year is a refinement of the particle shader. An intermediate option without shader is to bake a soft "top light" into the texture (lighter from above, darker from below) and tone the color of the particle.

### Gaps
- The number of frames for pipe (slow) smoke in sizzled games was not found; data is only available for explosions/pillars of smoke (64 frame).
- No description has been found of how smoke from pipes is textured into Witcher 3, RDR2, KCD;  Witcher 3 only says that the mod changes textures and particle numbers.

---

## Particle settings for thin readable plume: emission, life, size, alpha, speed, scatter, rotation, layers

### Takeaway
Public "recipes" give the order of magnitude: 25 particles / s during the life of 3–5 s (≈100 visible sprites) is already "dark smoke" of medium scale; for a thin pipe plume, you need less and paler. Growth of 2–3× size per lifetime, alpha "pulse" (rise and fall), horizontal component of the initial speed is more vertical for smoke to be carried. The order of drawing "old on top of young" and the division into 2–3 cluster improve the column.

### Cited Findings
- Epic, "dark smoke" in Niagara: Spawn Rate **25**; Lifetime **3.0–5.0 with** (random); Sprite Size **50–90** (food. UE = cm); Add Velocity X **12–32**, Y 0, Z **5–7** (sm); Acceleration Force Z **20**; Sphere Location radius **30**; alpha: **Pulse** (rise and fall) curve, color does not change over life;  M_smoke_subUV material Starter Content — [Epic Docs, Dark Smoke in Niagara](https://dev.epicgames.com/documentation/unreal-engine/how-to-create-a-dark-smoke-effect-in-niagara-for-unreal-engine)
- The apparent number of particles ≈ spawn rate × lifetime; smoke begins to modest size and grow to about **2–3×** per lifetime at a slow upward speed - [Ray's Unreal lessons](https://rays-unreal.netlify.app/m09_l02_creating_particles) (training note, weight is low)
- Steam over food: Uneven scale curve for life + drag for "rise and sprawl" — [Unreal forums](https://forums.unrealengine.com/t/how-to-make-a-niagara-sim-to-simulate-heat-coming-from-fresh-food/620400)
- Unity Learn, smoke: Start Lifetime **4**, Start Speed **1**, Start Size **10**, light grey Start Color — [Unity Learn, Lesson 7.1](https://learn.unity.com/tutorial/lesson-7-1-creating-visual-effects); lesson: Duration 10, Start Speed ≈ **2**, Noise Strength ≈ **0.1** — [Unity Learn, Creating Smoke](https://learn.unity.com/tutorial/challenge-creating-smoke-with-particle-systems)
- Sorting a column of smoke: author Skull & Bones avoid Z- sorting, preferring **squirrel** for smoke columns and advises to break the emitter into **2–3 smaller cluster** — [Skull & Bones](https://realtimevfx.com/t/smoke-lighting-and-texture-re-usability-in-skull-bones/5339)
- Source Engine (2004) has a ready-made "smokestack" entity with a basic spread, expansion rate, speed, initial/final size, frequency, jet length, **twist** and **wind-speed** — [Valve Developer Wiki, WiseSmokeStack](https://developer.valvesoftware.com/wiki/WiseSmokeStack) (page closed by anti-bot protection; parameter composition of the search snippet)
- In Witcher 3, the modder raised **particle-like** and the range of the higher LOD to make the smoke readable; the players thought the result was too tight — [CDPR forums](https://forums.cdprojektred.com/forum/en/the-witcher-series/the-witcher-3-wild-hunt/mod-discussions/8259220-mod-compilation-alternative-chimney-smoke)
- OpenGothic (local code of the project:)alpha particles - **linearly** from `visAlphaStart` to `visAlphaEnd`, but with forced ramps of build-up and decay on the first and last **10%** of life (comment: in a vanilla game, particles "even with a sharp transition" look like fade); size: linear from 1 to `visSizeEndScale`; linear `visTexColorStart`→`visTexColorEnd`;  `lspPartAvg ± lspPartVar` — `OpenGothic/common/graphics/pfx/pfxbucket.cpp`, 275, 609–636 (strings local repository file)

### Inferences
Starting ranges for **village-house** (all scores, in-game selections required; metre):
- Life: **5–9 with** (longer "than" Epic dark smoke, so that the plume is pulled out at 4–8 m and dissolves rather than breaks off).
- Issuance: **3–8 particle** → **20–60 sprites**; for a weak focus - the lower limit.
- Size: start **0.4–0.8 m** (slightly wider than the mouth of the pipe), end **×3–5**; growth faster at the (beginning if the engine can only linearly compensate for the initial speed of flight).
- Alpha One Sprit: **0.15–0.35** Peak for Thin Plume; increase in the first 10–20% of life, then a smooth decline to 0. The density of the plume is from the overlap, not from alpha.
- Speed: Upward **0.5–1.5 m/s** with attenuation (drag) or weak upward acceleration; directional spread **5–15°** mouth-water.
- Rotation: random starting angle 0–360°, slow rotation ±5–20°/s to avoid repeating the silhouette (if the engine supports sprite rotation).
- Layers: (1) dense nucleus "at" the mouth - short life, smaller size, higher than alpha, slightly darker; (2) thin wide "curls" - long life, large height, low alpha. Two emitters are cheaper than one with high density.
-  OpenGothic/ZenGin: Built-in 10% ramps are already available fade-in/out; to get "Pulse"(rise and)decline, `visAlphaStart` is enough `visAlphaEnd` = 0; growth of size through `visSizeEndScale` 3–5; the shade is "warmer at the base, cooler / lighter at the top" - through `visTexColorStart/End`.

### Gaps
- No published parameters of pipe smoke from studded games (Witcher 3, RDR2, KCD, Skyrim):  Nexus mod pages are closed for automatic reading (403), and no numbers are given in the Witcher 3 branch.
-  Source `env_smokestack` default values could not be (checked anti-bot protection Valve Developer Wiki).

---

## Soft particles / depth fade: why smoke is "cut off" by a roof or wall and how it is treated

### Takeaway
Hard line appears where flat sprites cross opaque geometry: hardware z test binaren. Treatment – in a pixel shader, compare the depth of the particle with the depth of the scene and extinguish the alpha at the transition (`saturate(scale * (sceneDepth − particleDepth))`), preferably along a nonlinear curve. This requires access to the depth buffer from the particle shader; without it, and by the size and size of the.

### Cited Findings
- NVIDIA, "Soft Particles" (Tristan Lorach, 2007): native z test – "binary, all or nothing", so a soft transition does not give; two ways are suggested – to read the depth buffer as texture (DX10) or to write depth into the second render goal (DX9); instead of linear fade, **nonlinear contrast curve** is proposed, the linear edges are still visible in the illustrations - [NVIDIA whitepaper](https://developer.download.nvidia.com/whitepapers/2007/SDK10/SoftParticles_hi.pdf) (according to the summary of the search; PDF unrecognized)
- Faid formula: `saturate(scale * (myDepth − sceneDepth))` quenches alpha at intersections and removes sharp edges; the same technique of rendering particles in the buffer 2×/4× of lower resolution against overdraw (8800 GTX, 1600×1200: 25 fps in full resolution → 51 fps mixed 4×4 → 61 fps low 4×4) — [GPU Gems 3, slur. 23](https://developer.nvidia.com/gpugems/gpugems3/part-iv-image-effects/chapter-23-high-speed-screen-particles)
- Particles do not write depth, so they can read the first opaque pixel behind them, [vfxdoc, fading](https://vfxdoc.readthedocs.io/en/latest/shaders/fading/) ()
- Synonymous: Depth Fading Particles / Soft Particles / Z-Feathered Particles; **Distance Fade** — quenching the alpha at the distance to the camera so that the particles do not "cut" the screen — [Realtime VFX Dictionary](https://www.tech-artists.org/t/the-realtime-vfx-dictionary/3417)
- Unity: Soft Particles they extinguish particles at surfaces in the depth buffer so that there are no hard edges; **Camera Fading**  Near/Far - quenching by camera — [Unity Standard Particle Shaders](https://docs.unity.cn/Manual/shader-StandardParticleShaders.html);  URP for soft particles in Shader Graph must be enabled to include Depth Texture in the Pipeline (Asset User Report) — [Unity Discussions](https://discussions.unity.com/t/urp-shader-graph-soft-particles/1534206)

### Inferences
- Engine support: particle shader must read the depth of the scene (in the delayed /forward+ render it is usually already there). Feid thickness "parameter" for smoke near the roof is of the order of **0.3–1 m** (estimate); too big makes smoke transparent on any wall.
- Bypass without soft particles (2002 engine of the year): put the **pipe-cut** emitter on 0.2–0.5 m; keep the starting size smaller than the width of the roof around the mouth; prevent particles from falling (without negative gravity in the smoke); wind demolition to direct so that the plume does not fall on the rooftop; use z-bias/shift to the camera carefully (in OpenGothic, the particle description has a flag `visZBias` — `OpenGothic/common/graphics/pfx/particlefx.h`; what he does, he hasn't been checked).
-  **camera fade** is also needed: a player passing through the fire’s plume sees the sprite’s "wall" in front of his face.

### Gaps
- Full text and code of NVIDIA articles not extracted (PDF not recognized by the tool); the contrast curve formula is not quoted.
- Whether the OpenGothic depth fade shader supports the particles (has not been tested this is the engine’s area of study).

---

## Smoke lighting: unlit, ambient, sun-lit; why does smoke glow or stain the sky at night; day and night

### Takeaway
Unlit-smoke tuned to a sunny day either glows at night or in (a physically correct) engine becomes "smolty"; there is no universal model. Cheap to expensive workflows: (1) the global time of "day brightness" (+ color)parameter that tones all unlit effects (RIME); (2) tinting at birth of a particle with light at the emitter point (Source); (3) sunlight " + ambient" (Skull & Bones); (4) six-way/particle-light (Unity HDRP/URP, Killzone). The "smoke glows at night" error is emissive/unlit or too strong ambient, and "smoke red/blue at night" is the tint of the sky/fog multiplied by the wrong color of the particle.

### Cited Findings
- RIME (Tequila Works,  Simon Trümpler): A common set of material parameters with "time of day" (brightness) and "day color"(orange in morning and evening, bluish in daylight); they tinted **unlit/emissive** effects, changing values updated everything at once without code — [Real Time VFX, simonschreibt](https://realtimevfx.com/t/klemen-lozar-smoke-help/7718/15); mechanism in UE — Material Parameter Collections, a common parameter for all materials, an example with a simulation of the change of time of day — [Unreal Engine blog, MPC](https://www.unrealengine.com/en-US/blog/material-parameter-collections)
- Branch "Opinions about particle lighting in modern PBR engines": smoke that looks good day and night "pitch black"; fixes (unlit-glow, reverse compensation eye adaptation, parameters for level artists, manual adjustment on the stage) are called hacks; "no one lighting model that can cover all situations" (cEssex, Star Citizen); particle illumination often "does not account for translucentity at all" (Leemon, praises DICE Battlefront); VFX-artists often test the effect in previews or in one lighting — [Real Time VFX](https://realtimevfx.com/t/opinions-about-particle-lighting-in-modern-pbr-engines/29454)
- Ibid (TheVman): Source Engine picker **the value of light at one point, the beginning of a particle system, at birth** and tone; minus - the particle retains the tint if it flies into the dark zone; plus - almost the behavior of lit particles at a price unlit — [Real Time VFX](https://realtimevfx.com/t/opinions-about-particle-lighting-in-modern-pbr-engines/29454)
- Skull & Bones: lighting **top-shader**: `Lighting = lightColor * lightmap + ambientColor`; supported **sun + 1 point source**; the target is different times of day, "where normal maps looks bad" — [Skull & Bones](https://realtimevfx.com/t/smoke-lighting-and-texture-re-usability-in-skull-bones/5339)
- Unity 6-way: daylight: The light of the sun and the sky through the smoke; at night - static / moving point and spotlight sources; ambient/probe lighting supported, **ambient-only** mode is the cheapest no (lighting light loop); probes quade are considered only 4 corners (artifacts near walls, outside usually not a problem) — [Unity Blog](https://unity.com/blog/engine-platform/realistic-smoke-with-6-way-lighting-in-vfx-graph)
- Unity: "Standard Particles Surface" — PBR-lighting; "Unlit" — faster, no lights — [Unity Standard Particle Shaders](https://docs.unity.cn/Manual/shader-StandardParticleShaders.html)
- Killzone Shadow Fall (GDC 2014, Valient): particles are illuminated in a common lighting passage through several reference points per particle, reusing shadow maps; transparency can be controlled by lighting (fog, dust) – [GDC2014 Killzone Graphics, slides](https://www.guerrilla-games.com/media/News/Files/GDC2014_Valient_Killzone_Graphics.pdf) (based on the search summary)
- inFAMOUS Second Son (Sucker Punch, GDC 2014, Matt Vainio): the smoke reacts to shadows and lighting, and the team ensured that the particles had the correct exposure at different times of the day; curl noise real-time — [fxguide](https://www.fxguide.com/fxfeatured/art-directing-effects-for-infamous-second-son/); [GDC Vault](https://gdcvault.com/play/1020158/The-Visual-Effects-of-inFAMOUS)
- Others have mistakes at night: smoke and explosions in UE "'strangely redden'" at night in dim bluish light — [Unreal forums](https://forums.unrealengine.com/t/my-smoke-explosion-particles-turn-strangely-red-during-my-night-cycle/2435056);  Arma smoke and dust are illuminated in color at sunset / dawn - [BI feedback tracker](https://feedback.bistudio.com/T77341) (snippet); Skyrim: dust/fog particles "'glow' with" dark nights fashion — [Nexus forums](https://forums.nexusmods.com/topic/8777738-help-making-particles-not-glow-when-using-true-nights); the brightness of the smoke in Skyrim with ENB is regulated by the intensity of the ENB — [Nexus, wind smoke mod](https://nexusmods.com/skyrimspecialedition/mods/78495) (particles as described in the issue)
- Glow/bloom: sprite glow to bloom so that bloom does not overlight; TAA/TSR/DLSS give ghosting to VFX — [Real Time VFX](https://realtimevfx.com/t/opinions-about-particle-lighting-in-modern-pbr-engines/29454)
- Premultiplified alpha: one mode `ONE, ONE_MINUS_SRC_ALPHA` and the fire α are also (drawn=0 Additive,)and smoke (RGB×α, α = transparency) — [JVM-Gaming](https://jvm-gaming.org/t/pre-multiplied-alpha-for-drawing-particles-in-one-pass/39549); [Wikipedia, Alpha compositing](https://en.wikipedia.org/wiki/Alpha_compositing)

### Inferences
- For the 2002 engine of the year without particle illumination, the minimum correct set is **global color multiplier** (like RIME): ~1.0 during the day and neutral-warm at dusk - orange shift, at night - a strong dimming (conditionally 0.15–0.3 from daylight brightness) and a cold shift (estimation). Requires one uniform variable in the shader of particles; emitters do not need to be changed.
- The next step – the "tint at birth" from the lighting at the emitter point (ambient + sun / moon + nearest fire) – is cheap and takes into account both the time of day and the shadow from the rocks / houses. For a pipe that does not move, the lack of the method (the particle carries the tint) is almost invisible.
- At night, smoke above the house is seen only as **dark silhouette in a slightly lighter sky** or in the light of the fire/moon; so at night, don't make it brighter than the sky. The lower part of the plume above the fire/fire can be illuminated warmly from below (fire), and the top left dark – this is "lit by fire"without a particle illumination system (assessment).
- "Smoke is painted by the sky" in a fog/atmosphere engine usually means that the particle is subject to distance fog or sky-ambient, calculated for opaque geometry; in a transparent particle with a low alpha, it dominates. Check separately for the night (estimate, sources only describe the symptom).
- The option of "hiding smoke at night" (reducing ppsValue/alpha) is mentioned in practice as an acceptable art choice; Escape  Tarkov shows reverse reception (flashes are visible mainly at night) - physically correct visibility depends on the background.

### Gaps
- No description was found on how exactly the day/night for pipe smoke was solved in Witcher 3, KCD, RDR2 (no public reports on this topic were found).
- How OpenGothic illuminates particles (unlit / ambient /night ambient) has not been tested;  `shader/materials/main.frag` has `diffuseLight()` with `scene.ambient` and `NightAmbient`, but whether it applies to particles is not known.

---

## Wind: Smoke removal from the pipe when there is no wind in the particle system

### Takeaway
Without global wind, the demolition is done by **emitter-level**: a constant lateral acceleration (a vector of "gravity" with a horizontal component), an inclination of the emission direction or a horizontal component of the initial speed; the variety gives a mild low-frequency noise (curl noise) if it is present. In Source and Skyrim, the smoke wind was a property of the particle system itself (wind angle/speed, wind force modifier), and Skyrim mods later connected the smoke to the weather wind.

### Cited Findings
- Epic "dark smoke:"the horizontal initial speed of X **12–32** is greater than the vertical Z **5–7**, plus upward acceleration Z 20 - plume falls sideways without a separate wind module — [Epic Docs](https://dev.epicgames.com/documentation/unreal-engine/how-to-create-a-dark-smoke-effect-in-niagara-for-unreal-engine)
- Source smokestack: the parameters of the angle and speed of the wind and twist (twisting) directly in essence - [Valve Developer Wiki, WiseSmokeStack](https://developer.valvesoftware.com/wiki/WiseSmokeStack) (snippet)
- Skyrim: mod makes smoke from pipes, fires, roasted dependent on **wind-power**, and therefore on weather - [Nexus SSE 78495](https://nexusmods.com/skyrimspecialedition/mods/78495) (as described in the issue); SKSE- **Particle Wind** mod applies wind to all particles, global force `fDefaultStrength` to ini, system overriding (templates like `*Smoke*`) to JSON — [Nexus SSE 174812](https://www.nexusmods.com/skyrimspecialedition/mods/174812); the same mod affects fire, torches, candles, steam, splashes of waterfalls — [PC Gamer](https://www.pcgamer.com/games/the-elder-scrolls/make-skyrims-weather-feel-more-impactful-with-this-particle-mod)
- Curl noise (Bridson, SIGGRAPH 2007): noise in a potential field, the rotor of which is divergent velocity, so the particles do not accumulate; for smoke, a separate component of surfacing upwards is needed — [The Little Grasshopper (Philip Rideout)](https://prideout.net/blog/old/blog/index.html@p=63.html)
- Unity Noise module (curl noise): High frequency noise for sparks, **soft low-frequency - for smoke** — [Unity Manual, Noise module](https://docs.unity3d.com/es/2020.2/Manual/PartSysNoiseModule.html)
- Curl noise — a very strong force, when combined with the wind, the wind force has to be significantly raised — [Autodesk Softimage, CurlNoise](https://download.autodesk.com/global/docs/softimage2014/en_us/files/iceref_CurlNoise_Framework.htm); the impact of noise directly on position can carry particles through surfaces — [Smode, Turbulence](https://www.smode.io/documentation/ref/compo/particles/field/turbulence.htm)
- inFAMOUS Second Son used real-time curl noise generation for particles — [fxguide](https://www.fxguide.com/fxfeatured/art-directing-effects-for-infamous-second-son/)
- OpenGothic: vector `flyGravity` (Vec3) each tick is added to the particle velocity - `ps.dir += decl.flyGravity*dtF` — `OpenGothic/common/graphics/pfx/pfxbucket.cpp`, string 461 (local file)

### Inferences
- In ZenGin/OpenGothic, smoke demolition can be done without a new system: `flyGravity` with a small **horizontal** component (constant wind, plume bends more strongly the higher) and a small positive vertical (surfacing); plus the `dirAngleElev/dirAngleHead` slope for the initial direction (estimation; unit — cm/ms² check in).
- So that the pipes in one village do not look "in line": one wind direction for the whole world (otherwise, neighboring smokes fly in different directions – immediately noticeable), but different strength and spread on emitters ± 20–30% (estimate).
- If the engine gives global wind (like Particle Wind in Skyrim) it is simpler to have one global direction/force variable that a shader or particle simulation adds to the speed, with a multiplier per emitter.
- No noise plume "- smooth tube"; cheap curl noise replacement - random initial speed spread + different life + sprites rotation (estimate).

### Gaps
- The wind power values for smoke in Skyrim (`BSWindModifier`, "Strength" in NIF) were mentioned in the issue, but the source page is not defined or opened.
- Demolition numbers (m/s) for pipe smoke in sizzled games not found.

---

## Examples of studded games and their parsing

### Takeaway
Deep public analysis of pipe smoke in Witcher 3, KCD, RDR2, Skyrim, Morrowind and Gothic Remake/Elex were not found; useful primary sources – reports and posts on smoke in general (Skull & Bones, Unity 6-way, inFAMOUS, Killzone) and mod discussions where players describe what's wrong with vanilla smoke.

### Cited Findings
- **The Witcher 3**:  Alternative Chimney Smoke mode – new textures, more particles, lower LOD removed, higher range extended LOD; changes only the particle files and textures; reviews – see the two error section — [CDPR forums](https://forums.cdprojektred.com/forum/en/the-witcher-series/the-witcher-3-wild-hunt/mod-discussions/8259220-mod-compilation-alternative-chimney-smoke)
- **Kingdom Come: Deliverance II**: players report "frozen" smoke from pipes ("it's just chimney smoke. It doesn't move"), particle tuning didn't help - [Steam discussions](https://steamcommunity.com/app/1771300/discussions/0/669453270933137499) (bug report, not official source)
- **Skyrim**: fashions connect smoke to wind and weather; brightness with ENB – through the intensity of particles — [Nexus SSE 78495](https://nexusmods.com/skyrimspecialedition/mods/78495), [Particle Wind](https://www.nexusmods.com/skyrimspecialedition/mods/174812)
- **Morrowind / MGE XE**: the Red Mountain smoke branch notes that the animated textures (Ghost Fence) animated close but in a distant render MGE XE become **static**So a realistic compromise is a static plume of ash — [Nexus forums, A Smoking Red Mountain](https://forums.nexusmods.com/topic/2608604-a-smoking-red-mountain)
- **Skull & Bones** (smoke and explosions at)sea: 64 frame flipbook + lighting masks, surface light sun + 1 spot, ramp repainting, "old over young" — [Real Time VFX](https://realtimevfx.com/t/smoke-lighting-and-texture-re-usability-in-skull-bones/5339)
- **inFAMOUS Second Son**: smoke responds to shadows and light, exposure by time of day, curl noise; one jerk-smoke generates more than half of the limit of inFAMOUS 2 — [fxguide](https://www.fxguide.com/fxfeatured/art-directing-effects-for-infamous-second-son/) (particles the latter is snippet-based)
- **Killzone Shadow Fall**: lighting of particles in the general passage, reuse of shadows — [GDC 2014 slides](https://www.guerrilla-games.com/media/News/Files/GDC2014_Valient_Killzone_Graphics.pdf)
- **RDR2**: found only a general analysis of VFX (clouds in real time for weather and time of day, fog over water) without smoke from pipes — [DTF](https://dtf.ru/id17412/62607-kak-v-red-dead-redemption-2-ustroeny-vizualnye-effekty)
- **RIME**: global Time of Day Tint for unlit Effects — [Real Time VFX](https://realtimevfx.com/t/klemen-lozar-smoke-help/7718/15)

### Inferences
- Repeated plot in the mods - **LOD range**: smoke from pipes is important precisely on the long-range plans of the village, and its switching off / thinning at a distance makes the village "inanimate"; but in the long run, he is the most likely to become "a fire". For long-range plans, a separate mode is needed (less particles, larger sprites, the same overall density) (estimate).
- Frozen smoke (KCD II) players notice immediately – movement is more important than detail.

### Gaps
- No smoke material was found in Gothic Remake (THQ Nordic/Alkimia) and Elex (Piranha Bytes).
- No GDC/80.lv/ArtStation-samples of pipe smoke were found in the RDR2, Witcher 3, KCD.
- Fashion pages Nexus (Witcher 3 #2751 et al) unable to read automatically (HTTP 403), descriptions taken from search snippets.

---

## How VFX leads take smoke: in motion or on frames, review criteria

### Takeaway
Smoke revue **movingly and in context**: timing and feeling of strength, the unified force of movement of all parts, the absence of illumination and fusion with the background, dissolution in the sky, checking under different lighting conditions. Frequent error – checking only in a preview window or in one lighting. There are no formal studio checklists in the public domain; criteria collected from public reviews and forum reviews.

### Cited Findings
- VFX-artists often test in previews or in one lighting and do not check other scenarios — [Real Time VFX, particle lighting](https://realtimevfx.com/t/opinions-about-particle-lighting-in-modern-pbr-engines/29454)
- Main edit in the review "smoke ball": to work on timing – in the current version, nothing transfers power – [Real Time VFX, Smoke ball](https://realtimevfx.com/t/smoke-ball-vfx/14850) (snippet)
- Simon Trümpler reworked the smoke effect so that "everything moves with one force" and dimmed the internal glow to highlight the bright core; the early prototype was discarded as too noisy – [Real Time VFX, Simon Trümpler sketchbook](https://realtimevfx.com/t/simon-trumpler-vfx-sketchbook/4177?page=12) (snippet)
- Smoke "torn" from the speed of the flame - the reason for another passage through the movement - [Polycount](https://polycount.com/discussion/comment/1705575) (according to the snippet)
- Criteria for pipe smoke: whether it dissolves in the sky, whether it is too dense, whether everyone has the same density, whether fires turn into fires at a distance — [CDPR forums](https://forums.cdprojektred.com/forum/en/the-witcher-series/the-witcher-3-wild-hunt/mod-discussions/8259220-mod-compilation-alternative-chimney-smoke); is the smoke moving at all — [Steam, KCD II](https://steamcommunity.com/app/1771300/discussions/0/669453270933137499)
- Readability failures: no focal point, fusion of the foreground and background in medium tones, illumination from addition of additives - [Ground Zero, Readable chaos](https://studios-groundzero.pages.dev/journal/readable-chaos) (low weight)
- Post-processing and TAA can change the appearance of VFX (ghosting, bloom) – so you need to watch in the final picture of the game, not in the editor — [Real Time VFX](https://realtimevfx.com/t/opinions-about-particle-lighting-in-modern-pbr-engines/29454)

### Inferences
Practical protocol for receiving pipe smoke for a small team estimate, (collected from the findings above):
1. **Clips, not footage**: 8–15 from each point of the video – the smoke is assessed by the movement (dissolution, rhythm, whether there is "a pulse" from the birth of particles). A pair of frames "was/became" - only for tone and density.
2. **Conditions matrix**: midday skylight; cloudy; sunset against the (sun counterlight); moonlight; campfire. Smoke should be read in all except, optionally, nights without sources.
3. **Background matrix**: in the sky, on a dark slope / forest, on the next house (checking "pancake" and cut on the roof).
4. **Distances**: close (camera fade, cut on the roof), 20–40 m (main plan), 100 + m (whether fire, did not disappear during the fire LOD).
5. **Criteria**: is it visible in the sky "without a white spot"; is it going to end, not end; is a separate sprit/round edge visible; are the same; does the entire plume move in one direction with one force; "doesn't" click flipbook; is there any lighting when applied.
6. **Cost**: number of living particles and overdraw per frame in a village with N pipes - before the view is accepted.

### Gaps
- No published studio checklists for VFX Smoke Reviews found; sources – Forum Reviews and Blogs.
- No data was found on how exactly the industry divides acceptance by video and by personnel; recommendation "clips for movement, frames for tone" – own conclusion.
