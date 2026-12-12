# The flame of the torch from the simulation (paragraph 7 "Method of the simulation")

User, 2026-11-12: Next step of torch fire - "Simulation of flame". That's the point 7 [torch-mark](README.md#approach).  `OWN_TORCH_FIRE` effect and torch in the port layer (8–9 points) - next steps.

**Outcome (2026-11-13).** The user chose the finished SmallFlame01 flame from the Unity Labs (CC0) set instead of his simulation. The atlas is assembled, its dimensions and measurements are at the end of the [journal](#final-atlas-smallflame01-2026-11-13). Mantaflow no longer tune.

## Goal

Flipbook of one flame of a wall torch. Loop 64 frame in the atlas 8 × 8, without visible junction and without strobe:
- solid body of flames - only up to ~10–13 overcrowd head 7 cm; languages and breakaway clubs up to 25–33 cm, they are visible only part of the time (with the 2026-11-13, [research](#exploration-after-three-circles-a-real-torch));
- yellow core at the bottom, dim orange edges, tips ragged;
- "puffing" 5,5–7 Hz - three times more often than that of the brazier; tips quiver.

The numbers of the standard - in [torch-mark](README.md#the-standard-what-it-looks-like-in-life).

## What's there

Pipeline of the Edda hearth, accepted by the user 2026-11-02 ([hearth](../city-hearth/fire-composition.md), [disassembly of fire, section 8](../../../engine/2026-11-01-fire-rendering.md#8-plan-for-a-custom-flame-flipbook)):
- **Simulation.** Mantaflow  Blender 5.2 on Ryzen: Source feeds fuel from the surface through noise. Rendering Cycles on GPUEmissions only: power on the grid `flame`, color is a black body `temperature`. Linear EXR on a black background.
- **atlas** — `fire_atlas.py`:
  - pairs of frames are averaged in motion lubrication;
  - the loop is stitched by the transition of the last 16 frames to the first 16;
  - soft shoulder through the channels: the core goes into yellow and white;
  - DXT5.
- **Engine.** Flipbook `particles.d` to 8 × 8: your frame at the particle, mixing neighboring frames, `yaw` cards, permanent language `steady`.

## What's new in the torch and how to deal with it

- **Small scale.** Mantaflow the flames come out smooth and slow like a candle ([blenderartists](https://blenderartists.org/t/creating-small-fires-with-mantaflow/1274213), Packt 's book on simulations in the film Blender). Accepted settings are taken at the fire in 40 cm, the torch is five times smaller. Therefore, the scene is considered on two scales, ×1 and ×2. We measure the pulse rate in both.
- **Pulse rate.** The frequency is determined by the speed of display of the atlas (`fps` flipbook). The run measures the pulse rate along the brightness curve and tip height (`flame_pulse.py`). The speed of the display is selected so that the pulse in the game comes out 5,5–7 Hz. The scale ×2 frequency Heskestad lower √2 times, and this too is corrected by the speed of the display.
- **Loop length.** Cells go at 32 c / s: at 6 Hz, " about 5 frames are accounted for per pushe, the loop lasts 2 s Flipbook in 24 k / s (like the hearth) would give 4 a frame on the "puff", and mixing frames would smear it. The shaking of the tips of 10–15 Hz Flipbook will not hold. It gives the flicker of the emitter and light (point 4, already in the `main`).
- **Loop joint.** Transitioning to 16 frames between two different languages gives a dual language.  EmberGen users remove the joint by selecting the loop window ([forum JangaFX](https://forums.jangafx.com/t/optimizing-flipbooks-for-games/2023)). `fire_atlas.py --search` chooses the window in the run that has the tail and the beginning closest to each other.
- **Cell size.** Flame 30 cm with 1 m takes up near 280 px high-altitude 1080p, with 2 m, about 140 px. Therefore, the cell 128 × 256 (1,6 mm per texel in the simulation voxel about 3 mm) atlas 1024 × 2048, DXT5 — 2 MB. The render goes to 256 × 512 and decreases when assembled.
- **sap** — not in this flipbook. It folds with the background (ADD), and dark smoke needs transparency. The soot - particles of the effect (paragraph 8).
- **Two kinds of.** Render front and side of one simulation. The second type gives a second card without correlation with the first if the 8 point takes two cards.

## Approach

1. **`scripts/content/fire/torch_flame.py`** — scene Blender:
   - torchhead cylinder ⌀ 7 see height 10 cm; body is an obstacle, the shell is a source of fuel with noise;
   - domain 0,3 × 0,3 × 0,6 m (×S), sides and tops open;
   - 64 k/s, 5 s; first 1,5 s – overclocking, they are not rendered;
   - renderings are two ortho-species, 256 × 512.
2. **Run on Ryzen** through `gq`, scale ×1 and ×2. Data on `/mnt/shared/gothic-ai/wall-torch/flame-sim/`.
3. **`flame_pulse.py`.** Pulse frequency by brightness and height of the tip, spectrum and graph, display speed under 6 Hz.
4. **atlas** — `fire_atlas.py` window-shopping.
5. **Showdown.** Clip loop as it is played by the engine: mixing adjacent cells, the size of the flame with the 1 m 1080p, ×1 and0,25three laps in a row. Next to it is a cell leaf and a pulse curve.

## Accepting this step

View is taken by the user by the loop clip. Fences (c 2026-11-13; height - above the top of the head, "lights" - brighter than 5 % of p99 frames):
- pulse 5,5–7 Hz;
- solid body (luminous ≥ 95 % of the time) - not higher than 13 cm;
- half the time glows to 18–28 cm, 10 % of the time - not higher than 35 cm;
- oscillation of total brightness - not less 10 %;
- lifting of parts - 1,5–2,5 m/s;
- junction not visible at ×0,25;
- there is no flat saturated "stove" at the base (r1 fire error).

Heights, vibrations and lifting measure `flame_pulse.py`.

## Exploration after three circles: a real torch

User, 2026-11-13, on r3 clip: "fire 'too intense for a torch'"worth looking at how to make torch more realistic. The third round rule is the selection until the reason is clear.

**How a real torch burns.**
- **Three zones of flame** ([McCaffrey, NIST](https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nbsir79-1910.pdf)):
  - bottom-up;
  - there's a cluttered area above it, where languages and breakaway clubs are, I mean, no;
  - above is a jet of hot gas.

  For 1,5–3,5 kW its ratio (borders 0,08 and 0,2·Q^0,4 m) give a solid body up to 9–13 cm, and languages up to 23–33 cm part time. The average height of the Heskestad flame, 21–32 cm, is the height where the flame is seen half the time, not the height of a solid body. Our "language 25–35 cm" reads like a solid language of this length, and it was a standard error [Inference].
- **The flame is almost transparent.** Small flame soot misses 80–93 % of background ([booger-law](https://www.thermalradiation.net/webappendix/webappendixD2.html), estimation). The flames only seem bright: about 10⁴ cd against wall-piece. Adding a flipbook with a background (ADD) is what transmits it.
- **Speed.** The gas is traveling at a speed of about 1,5 m/s per 5 cm and 2–2,5 m/s higher. The club passes the flames for 0,1–0,15 s [B, by ratio McCaffrey].
- **Pulse** 5,7–6,3 Hz at the head 7 cm ([Cetegen and Ahmed](https://arxiv.org/pdf/1803.10400), [survey](https://repository.lboro.ac.uk/articles/journal_contribution/A_review_of_research_and_experimental_study_on_the_pulsation_of_buoyant_diffusion_flames_and_pool_fires/9547682)). There is no source for the brightness swing, ±15–25 % - still estimate.
- **Light is like a small fire, nothing more** ([Medina-Alcaide etc., 2021](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0250497), torch-storage):
  - the best torch gave 21,9 lux in 40 cm, that is, 3,5 cd, about three candles (in the 14 article cd, but with its own suites it does not converge);
  -  21–61 min;
  - if you wave a torch, the light grows 3–6 times.
- **sap.** From the same article:
  - tar and birch bark give thick black smoke, juniper and oak - white;
  - with resin, the torch burns brighter, but less; fatty.

  Houdini in the example of a candle, it releases soot only from the tip of the flame ([SideFX](https://www.sidefx.com/docs/houdini/pyro/pyro_configure_candleflame.html)).
- **How games get wrong** ([realtimevfx](https://realtimevfx.com/t/looking-for-some-tips-for-creating-realistic-fire-effects-in-real-time-vfx/28143)):
  - simulations move too slowly and the flames don't flicker;
  - the orange brightness is read in a solid spot;
  - one flipbook on all the lights gives you a fake.

  Edges are made clear: narrow emission range, 0,1–0,2 on the flame grid ([Houdini lookdev](https://www.sidefx.com/docs/houdini/pyro/lookdev.html)). In Tomb Raider, a torch is a loop of a pre-rendered flipbook on a subdivided plane ([analysis](https://simonschreibt.de/gat/tomb-raider-laras-hot-secrets)).

**Our flames against the present** (`flame_pulse.py`, front view, height above the top of the head, threshold 5 % of p99):

| | Continuous body (≥ 95 % of time) | Half the time | 10 % time | Wake up, m/s | The fluctuation of brightness |
|---|---|---|---|---|---|
| torch-torch [Inference] | up to 9–13 cm | ~20–30 cm | up to 23–33 cm | 1,5–2,5 | ±15–25 % (sourceless) |
| r1 ×2, show-off ×2,3 | up to 20 cm | 23 cm | 26 cm | 1,7 / 2,7 / 3,7 | 2 % |
| r3a ×1 | up to 27 cm | 33 cm | 39 cm | 1,6 / 2,4 / 3,1 | 3,5 % |

The ascent is indicated at altitudes 3, 10 and 18 cm.

**Conclusion.**
- **Speed's normal.** Too slow simulation, too often error, we don't have.
- **Average altitude is almost normal** at ×2.
- **"Too much fire" from form in time.**
  - A solid body is 2–3 times higher than the present.
  - There is almost no intermittent zone: the flame is a pillar with a sharp end, not a short body from which tongues break away. In the eye, such a pillar reads with a great fire.
  - Brightness fluctuates 5–10 times weaker than the present.
- **Reason** [Inference]. The flame clamps the toroidal vortex at the base, and the top is torn off by the club. In the 3 mm Mantaflow grid, this vortex almost does not resolve the problem. The fuel is constantly flowing, so the flames are constantly flowing. The scale of ×2 vortex does not save: there it is also weak (2 %).

**Approach** [Inference]:
1. **Forced puffing.** Fuel supply is modulated at 6 Hz, frequency and strength walk on the ±15 % (`torch_flame.py --puff`). This is how flames are excited by sound in laboratory experiments. The flame should burst into tongues on its own, at ×1 scale and in real time, without accelerating the display.
2. **Threshold emission** (`--ramp`): the dim part of the grid of flames doesn't glow, the core at the bottom is brighter, the edges are clearer.
3. **Acceptance** — fence above and clip to the user.
4. **The tips of the soot** and drops of resin - particles of effect (paragraph 8). The light of the torch is not brighter than a small fire (paragraph 9).

The adopted flipbook goes into the effect of `OWN_TORCH_FIRE` (paragraph 8). They are watching it again in the game, with the video clips from [torch-taking](README.md#acceptance).

## Finished kits and tools (2026-11-13)

After p1, the user asked if there was a ready-made solution. It's there. Before this review of the finished was not done: the study was about the type of the real torch and setting up the simulation.

| What | License, price | What gives | What we don't know |
|---|---|---|---|
| Flipbooks of flame Unity Labs: Flame02, Flame03, Flame03-hollow, SmallFlame01 ([Unity, 2016](https://unity.com/blog/engine-platform/free-vfx-image-sequences-flipbooks)) | CC0 |  Houdini flames: thin sheets with clear edges. Ready-made atlases and frames EXR and TGA, archives 2,5–21 MB | Checked in u1 sample (magazine): 480 frames, after ignition there is a smooth combustion |
|  VDB simulations from JangaFX: Small Camp Fire (200 of frames 59 MB), Simple Fire (101 frame, 65 MB) ([JangaFX](https://jangafx.com/software/embergen/download/free-vdb-animations)) | CC0 | Volume of EmberGen. Rendering our Blender scene, packaging `fire_atlas.py` | Scale and view. Does our render read their grids |
| Flipbooks "real fire" CGHeaven: fires, fires on the ground, flamethrowers 6×6 and 8×8 ([CGHeaven](https://cgheven.com/blog/real-fire-flipbooks-for-unity-unreal-blender)) | CC0 according to the site | Ready atlases | No torch. How done, unsaid |
| EmberGen ([JangaFX](https://jangafx.com/software/pricing)) |  300 $ for perpetual indie license with year of updates;  14–30 -days | Real-time simulation on a video card, export of flipbooks. Windows  Linux, from GTX 1060, macOS, no | Works through a window: the user leads it to Ryzen  |
| The actual fire is captured: ActionVFX and Undertone FX ([80.lv](https://80.lv/articles/creating-a-vfx-fire-pack-for-unity-unreal-engine)) | Paid sets | The film is cut into loops and put in the atlas 4k | — |

**How they're applied.** In games, the tongue of flame is a particle. The emitter gives birth to several particles per second, each losing its flipbook, rising and going out. Tongues are broken by themselves, no loop joint. Our engine can do this: a particle with `flipbook` starts from its frame (`particlecontent.h`).  `steady` mode is one card-loop, like a fire.

**Next step.**  Flame03 and SmallFlame01 sample collected, see journal, sample u1. If the view is accepted, Mantaflow is no longer configured. If not, VDB from JangaFX via our render. EmberGen paid, this is the decision of the user.

## Log

**2026-11-12, r1** (`/mnt/shared/gothic-ai/wall-torch/flame-sim/s1`, `s2`). Combustion 0,75, 1,2 fuel, lift `beta` 1,2. Cell ×1 — 3,1 mm, ×2 — 6,2 mm; 320 frames at 64 k / s, render with 97-go.

| Scope | Pulse tip | Tips height (97 %) | The fluctuation of brightness | Showing under 6 Hz |
|---|---|---|---|---|
| ×1 | 3,9 Hz | 48–57 cm, rests on the top of the frame 60 cm | 3 % | 49 cells/s, loop 1,3 s |
| ×2 | 2,6 Hz | 27–33 flare-scale | 2 % | 75 cells/s, loop 0,85 s |

- **Frequency.** Frequency ratio 1,5 near2law D^−½ at Mantaflow run. But both frequencies are below 5,5–7 Hz. The ascent comes in frequency as √β, so r2 tries to lift 2,5.
- **×1 — not a flame, but a plume.** The smooth orange column 50+ cm goes off the frame, there are no ragged tips. The fuel burns slowly, and on a small scale the tongue is pulled out.  r2 combustion 0,95, 1,0 fuel, flame vortex 2,0.
- **×2 tongue-like,** but his pulse would have to be accelerated by a 2,3 -fold.
- **The glowing box in place of the head.** The inflow from the closed mesh fills with fuel and its volume. In r2, the emission inside the head is masked by position. The flames around the head, in front and behind it, remain. In the game, the head draws a mesh; where to put the card relative to the head, decides the point 8.
- **Light under the head.** The closed bottom of the domain in 2 cm under the head collected flames. In r2, the domain is open from all sides.
- **The hinge window** (`--search`):  0,28–0,29 vs. 0,30–0,31 at the end of the run at ×1, 0,19 vs. 0,21 at ×2. The win is small: the flat plume all the windows are similar.

**2026-11-12, r2** (`flame-sim/r2a`, `r2b`). Scale ×1, 0,95 combustion, 1,0 fuel, flame vortex 2,0. Emission inside the head is masked, the domain is open from all sides. Rise: 1,2 in r2a, 2,5 in r2b.

| Variant | Peak brightness | Height of tip above head | The fluctuation of brightness |
|---|---|---|---|
| r2a, `beta` 1,2 | 5,25 Hz | 31 cm (26–38) | 3,4 % |
| r2b, `beta` 2,5 | 6,2 Hz | 43 see, top of the frame | 3,9 % |

- ** r2a 's pulse and length are almost on target.** If you play the cells at 32 f/s, that is, in real time, the pulse will come out 5,25 Hz.
- **The tip curve (97 %) is broadband**, with peaks 6, 9 and 12 Hz. It's the shaking of the ends, "not puffing.".
- **Slow component of 1,2 Hz in brightness** it is caused by fuel noise drift (1,5 per second).
- **The species is still wrong.** It is a narrow, flat orange pillar as wide as the head, with no bright core at the head and no dim tips. In place of the head is the contour of a box of flame around it.
- **The reason is in the render, not in the simulation.** The emission was only on the `flame` grid, and the cooled top of the plume glowed like a core. Soot glows according to the Stefan-Boltzmann law, as T⁴, therefore tip-toe 1300 K kernel-dimple 1900 K fivefold. From here:
  - emission r3 — `flame · (T / 2000 K)⁴`;
  - head - holdout, like a boiler at the hearth.
- **Render from the finished cache didn't come out.** Fresh scene in `ALL` and `MODULAR` modes does not read cache. `REPLAY` reads it in the grid with open `.blend`, but the render from the script is still black. Therefore, r3 is re-considered with settings r2a.

**2026-11-12, r3** (`flame-sim/r3a`, `r3b`).  r2a simulation counted again, with `flame · (T / 2000 K)⁴` emission and head-holdout. Rise: 1,2 in r3a, 1,6 in r3b.
- **Simulation is deterministic:** r3a gave the same peak of 5,25 Hz brightness that r2a.
- **T⁴ I gave you almost nothing.** The tips became slightly dimmer, but the pillar remained flat. The gas in the column for 30 cm almost does not cool down, and the fluctuation of brightness is the same 3,5 %. The real torch has ±15–25 %, with tongues and tongues being pulled off.
- **The head circuit is still there.** It is given by the layer of flame in front of the head, not inside it. In the video, the head is closed by a dark rectangle, as a hindrance in the game (`flipbook_clip.py --occluder`).
- **r3b (`beta` 1,6):** peak brightness 2,6 Hz, tip - 34 cm above the head, the plume is even longer.

**Withdrawal after three laps.** Scale decides, not combustion and not emissions. The ×2 scene from r1 is the only one where the tongue of the drop came out: wide at the head and tapering to the tip. All ×1 variants read like a plume of smoke. This is consistent with Mantaflow 's poor view of small scenes. The short loop ×2 (0,85 s) was the result of sampling the " = cell pair frames" rather than simulation. If we take a cell from 4–5 frames of long run ×2, then when showing 32 cell / s on the "puff" you will have the same 5 cells, and the loop will last 2 s the. Selection stopped according to the rule about the third round, the output is shown to the user. Clips - `flame-sim/review/` on the storage `torch-flame-r3.mp4` (×2 | r3a | r3b, 6), `clip-r3a-slow.mp4` (×0,25).

**2026-11-13, r4** (`flame-sim/r4a`, `r4b`). Scale ×2 and 640 frames (10 s), combustion r1: combustion 0,75,  1,2, `beta` 1,2, 0,5 noise drift per second.  r2–r3 corrections saved: open bottom, head -holdout, glow on T⁴.  r4a has a 1,4 flame vortex and a 0,5 gas vortex, as in r1;  r4b — 2,5 and 1,0. Heights - when shown ×2,3:

| Variant | It's a solid body | Half the time | 10 % time | The fluctuation of brightness |
|---|---|---|---|---|
| r4a | up to 17 cm | 21 cm | 23 cm | 3,1 % |
| r4b | up to 15 cm | 17 cm | 19 cm | 3,4 % |

- **Same pole with sharp end,** only lower than in r1. Stronger vortices don't burst the flames.
- **Pulse peak blurred** (1,7–3,5 Hz), no net "puffing".
- **Conclusion:** ×2 scale gives the shape of a drop, but the cause does not cure. We'll count the flames in ×1.

**2026-11-13, p1, p2: forced-puffing** (`flame-sim/p1`, `p2`).  r2a combustion: 0,95 combustion, vortex of flame 2,0, `beta` 1,2. Scale ×1, 320 frames. Fuel supply pulses at 6 Hz, frequency and strength walk on the ±15 % (`torch_flame.py --puff 6`):
- p1 — fuel 1,2, in a 20 % dip from peak;
- p2 —  1,4 fuel, in failure 0.

The renderer came with two glow thresholds: `0 1 1` (all flame) and `0.1 1 1.5` (threshold). Impression - 32 cells / s, that is, in real time.

| Variant | It's a solid body | Half the time | 10 % time | The fluctuation of brightness | Pulse | Climbing 3 / 10 / 18 cm |
|---|---|---|---|---|---|---|
| fence | ≤ 13 cm | 18–28 cm | ≤ 35 cm | ≥ 10 % | 5,5–7 Hz | 1,5–2,5 m/s |
| p1, fire-blaze | 16 cm | 28 cm | 39 cm | 14,9 % | 6,25 Hz | 2,1 / 3,1 / 3,7 |
| **p1, threshold** | **13 cm** | **23 cm** | **31 cm** | **14,2 %** | **6,25 Hz** | 2,2 / 3,2 / 3,8 |
| p2, threshold | 11 cm | 24 cm | 35 cm | 18,7 % | 6,29 Hz | 2,5 / 3,1 / 3,4 |

- **Puffing tears the flames.** A short body at the head, over it tongues and clubs that come off and go out. The fluctuation of brightness has increased by 4–5 times, the pulse is at 6,25 Hz without accelerating the display. p1 all the fences pass through the threshold except the lift.
- **Top lift - 3,2–3,8 m/s,** one and a half times faster than the estimate 2–2,5. In the next run, try `beta` below.
- **Loop joint.** Window – end of run: 0,31 joint with median 0,37–0,44, no double tongue on the belt of cells around the junction (`review/seam-puff.png`). For the final flipbook, puffing should be made strictly periodic at the length of the loop: 12 "fuffs" for 2 s, frequency fluctuations are multiples of 0,5 Hz. Then the phase at the junction will coincide on its own.
- **What else you see on the footage:**
  - the flame glows as a cloud of grain, not thin sheets with clear edges.  `0.1 1 1.5` threshold helped little, is already needed (0,1–0,2 range, as in the Houdini);
  - column as wide as the head, drops as in ×2, no;
  - the flame in front of the head glows, in the clip it is closed by a dark rectangle.

Clips - `flame-sim/review/` on storage:
- `torch-flame-puff-x1.mp4` (r3 | p1 | p1 threshold | p2 with a threshold 6 c) and `torch-flame-puff-x0.25.mp4` (8 s);
- two frames via 1/12 s — `frames-puff.png`.

###  u1 sample: finished flame Unity Labs (2026-11-13)

Seven archives of the set (CC0) are downloaded, a copy is `flame-sim/unity-labs/` on storage. What's inside:
- **Sequences** Flame03  SmallFlame01-temperature – 480 of staff EXR. The first 100 frames - ignition, then even combustion, that is, the material is suitable for a loop.
- **Size of frame** squirrel: Flame03 — 128 × 240, SmallFlame01 — 160 × 320.
- **Atlases of the set** — 16 × 4 cell-wise 128 × 256.  Flame02 and Flame03 atlases in EXR OpenCV are not read.

Assembling our cell (128 × 256 at 0,3 × 0,6 m) – new `scripts/content/fire/flame_cells.py`, packaging — `fire_atlas.py --step 4 --blur 2 --fade 6 --search`:
- **Flame03** — without scale, the bottom of the frame on 8 cm above the bottom of the cell: the base is wider than the head and covers it. `--luma-gain 0.243`.
- **SmallFlame01** — `--sx 0.58 --sy 0.46 --crop-bottom 8 --base-m 0.085`. The flame is narrow and high, so the height is compressed more strongly.
- **Colour** both sets gradient for SmallFlame01 (`--ramp`), blue × 0,3. Without it, the core is white. The red channel of the gradient was continued beyond the cut: otherwise, after the decrease, pale olive spots appeared.

**Speed of display.** Time in set is conditional. The lift hits the fence at 260 frames per second. At step 4 is 65 cells/s and loop 0,98 s.

| Variant | It's a solid body | Half the time | 10 % time | The fluctuation of brightness | Pulse | Climbing 3 / 10 / 18 cm |
|---|---|---|---|---|---|---|
| fence | ≤ 13 cm | 18–28 cm | ≤ 35 cm | ≥ 10 % | 5,5–7 Hz | 1,5–2,5 m/s |
| p1, threshold | 13 cm | 23 cm | 31 cm | 14,2 % | 6,25 Hz | 2,2 / 3,2 / 3,8 |
| Flame03 | 10 cm | 18 cm | 24 cm | 6,8 % | 6,7 Hz at the tip, no peak brightness | 1,6 / 2,1 / 2,7 |
| SmallFlame01 | 15 cm | 21 cm | 25 cm | 7,4 % | peak near 6 Hz no | 1,4 / 1,9 / 2,5 |

- **Type.** Layers and languages with clear edges, yellow core, orange-red edges. Grain and flat pole, like p1, no. SmallFlame01 sharper and smaller, Flame03 softer and wider.
- **What's not going away.** oscillation of brightness about 7 % when guarded from 10 %.  SmallFlame01 has a solid 15 cm body and no pulse around 6 Hz.
- **Loop joint.** Going to 16 cells gives double flames to a quarter loop. With the transition to 6 cells (0,09 s) the double is short.  0,40 junction at 0,55 median in Flame03 and 0,82 at 0,97 y SmallFlame01 (`review/seam-ready.png`).
- **The loop is half as short,** than p1: 0,98 against 2 s. Material at the present speed of all 1,46 s
- **Permission.** SmallFlame01 cell-lock 93 × 144 px.

Clips - `flame-sim/review/` on storage:
- `torch-flame-ready-x1.mp4` (p1 | Flame03 | Flame03 at half speed | SmallFlame01, 6 s) and `torch-flame-ready-x0.25.mp4` (Flame03 | SmallFlame01, 8);
- two frames via 1/12 s — `frames-ready.png`;
- satin — `atlas-flame03.png`, `atlas-smallflame01.png`, DXT5 — `flame-sim/ready/`.

### Final atlas: SmallFlame01 (2026-11-13)

User selected SmallFlame01 from the sample clip u1. The point is only sharpness: the cell is cut off from the frame of the set, the flame on the screen is the same.

- **Cell** 128 × 256 coats 21,75 × 33,6 cm: Tex 1,7 × 1,3 mm instead of 2,3 mm. The frame of the set is reduced by only 20 %, before almost half.
  `flame_cells.py … --sx 0.8 --sy 0.8205 --base-m 0 --crop-bottom 8 --fade 14 --cell-h-m 0.3364 --ramp … --blue 0.3`, packaging.
- **Card in play:** 21,75 × 33,6 see in the center of the head, its bottom at 3,5 cm below the top of the head. Impression - 65 cells / s, loop 0,98 s
- **Measurement:** solid body 14 cm, half the time 20 cm, 10 % of the time 25 cm oscillation of brightness 7,4 %, rise of 1,4 / 1,9 / 2,5 m / s.
- **Outside the fences:** body at 1 cm above, oscillation less than 10 %, pulse around 6 Hz in brightness is not. View received by the user's eye. Pulse and vibration will give the `flicker` emitter and lamp (point 4 "Method" of the torch): it multiplies the brightness of the particles.
- **`flipbook_clip.py`** got a `--aspect` for non-square teksels and draws the head below the card.

Files in storage, `flame-sim/`:
- atlas DXT5 1024 × 2048, 2,8 MB - `ready/smallflame01.dds`, his PNG — `review/atlas-smallflame01.png`;
- clip "former | cell cropped" as with 0,67 m - `review/torch-flame-cell-x1.mp4`, two frames — `review/frames-cell.png`;
- quarter-loop — `review/torch-flame-final-x0.25.mp4`.
