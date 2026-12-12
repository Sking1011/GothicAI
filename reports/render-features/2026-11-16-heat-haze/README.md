# The Marevo over the fire

 16.11.2026"user request: We can add some shader to the fire so you can see that the heat is coming from the fire, such a shaking of the"air, then "Yes, do it.". In the project, there was no such effect: a note - a study before the first sample, a method and acceptance.

**Status on 16.11.2026.** The engine can be a marevo: the `haze` field has its particle effect and a separate passage after all transparent things. The sample stands on the fire (`campfire-7`), taken on the Mac; video of the couple sent to the user. User on the video of the couple: "Yes, turn on" - a hare of fires is included in the working content set `working-27`, the game is reassembled from the `main`. At torches, roasters and hotbeds, the marevo is collected by 17.11.2026 (user word "Marevo everywhere") and filmed on Mac by a set `haze-view-3`; by the user's word "Yes, turn on" (17.11.2026) is included in the working content set `working-30`.

## Real-world appearance

- **Reason.** Hot air is less cold, its refractive index is lower: in air `n − 1 ≈ 2,9·10⁻⁴` with 300 K and three times less 1000 K. The beam that passes through the boundary of the jet is deflected by fractions of a milliradian.
- **The magnitude.** Behind the fire, about a meter wide, the total deviation is of the order of 0,3–1 mrad. Object in 3 m behind fire shifts to 1–3 mm. Shift small; the hare is visible because the small details of the background shake quickly and indiscriminately.
- **Form.** Cells several centimeters in size rise at a speed of about 1 m / s and live fractions of a second. Strongest above the flame, higher melts and extinguishes at 1–2 m. Shift is mostly transverse.
- **That trembles.** Everything you see through the hot air: wall after fire, smoke, top of the flame itself. What is before the fire does not tremble.
- **Range.** With 10 m and further, the shift is less than a pixel and the marsh merges with the background.

Numbers - estimate by reference air optics, not measured.

## How others do and where they are wrong

The usual technique is to distort the finished frame: particles or a grid write a shift, the frame is read with a shift. Pitfalls:
- **Overwhelming.** A shift of a few centimeters and large cells give "water" or "jelly" instead of air. In games, the marevo is stronger than the present, but keep it within a centimeter.
- **Foreground.** A shifted sample hits an object in front of a fire, and its outline is smeared into the air. Healed with depth reconciliation.
- **Reading the wrong shot.** If you read the scene before the water, fog and particles, inside the marsh they disappear.
- **Temporary smoothing.** Trembling without vectors of motion, smoothing partially eats; sliding away.
- **Cost.** Large full-screen sprites close and a copy of the frame.

## What's in the engine

- The "Ghost" (`mainGhost`) material reads an opaque scene preserved to water, fog, decals and particles (`stashSceneAux`) and is not mixed in. For the marsh is not suitable: inside the sprite would disappear water, fog, flame and smoke.
- Particles can be drawn with this material (`main_pfx_x`), the original effects do not use it.
- A copy of the frame in one pass - pipeline `copy`.
- Depth of opaque scene for sampling — `sceneDepth`.

## Approach

- **Field of effect** `particles.d`: `"haze": {"shift": 3, "cell": 5}` — the largest shift and size of the noise cell, see. This effect is drawn by the material "ghost" without recording depth; its alpha and size define strength and area.  `hdr` and `flipbook` are not combined.
- **Passage** `Renderer::drawHaze` after all the transparent things: the frame is copied to `sceneHaze`, sprites of the marsh read the copy with a shift and write the result into the frame. If there is no haze in the frame, there is no copy or passage.
- **Shayder** `mainGhost` for particles (`main.frag`): noise in world coordinates of two octaves, rises at 1 m/s and changes over time; the shift is set in centimeters of the world at a sprite distance (through the size of the pixel in the world), so with the distance it decreases itself; fade to the edge of the sprit and with alpha particles. The sample that got to what is closer to the sprit does not move. Temporary smoothing mask rises with the force of the marsh.
- **Contents.** Sprit size, spread and lifetime go beyond the width of fire. Torch: `OWN_TORCH_HAZE`, sprites 30 cm, 1,2 s, shift 2 cm at 4 cm A separate part of `torch-haze-*` (`scripts/content/fire/torch_haze_set.py`), per emitter for each of the 143 torches. Roast: `OWN_BRAZIER_HAZE`, 48 cm, 1,5 cm. Focus: `OWN_HEARTH_HAZE`, 60 cm, 0,8 s - the mare fills the opening above the flame and ends at the jumper. Fire: the effect of `OWN_CAMP_HAZE` - sprites 80 cm, born above the flame, rise to 0,9 m / s, expand one and a half times and extinguish beyond 1,9 cm.

## Log

**16.11.2026, four-assemblies before the show.**
1. The passage washed the mask of temporary smoothing under itself: flames and smoke under the haze went point ripples. The mask is now mixed, not rubbed.
2. Shift 1,2 cm and 3 cm gave the same measurement of background jitter. Debugging footage showed that the force, parameter, noise and foreground protection work, and there is no shift in the frame.
3. The reason is temporary smoothing (Mac — TAAU on 2/3 of the frame): tremor without motion vectors was averaged into blur. Mask smoothing under the haze raised to 1 on the strength of the marsh; and then you see the shift.
4. Working numbers: shift 3 cm, cell 5 cm. On the neighboring frames with 4 m, the mast and tackle behind the fire slightly "float", the contours do not break; at the shift 10 cm thin tackle burst into pieces.

**17.11.2026, fire-water.** Couples "without marsh | with marsh" on Mac (`haze-view-3` vs. `working-28`): day torch with 1 and 3 m and night, roasting day and night, normal and wide fireplace. Measurement - the average difference of neighboring frames in the area above the fire, the levels of the 255:

| Location | No marsh | With a marsh |
|---|---|---|
| Torch, shutter behind the flames | 5,1 | 10,0 |
| Roast, wall behind flames | 0,35 | 0,89 |
| A normal fireplace, back wall of the fireplace | 0,90 | 1,53 |
| Wide fireplace, back wall of furnace | 1,52 | 2,27 |
| Wide fireplace, lintel in front of fireplace | 0,00 | 0,00 |
| Outside the (fire frame angle, carpet) | 0,07; 1,28 | 0,07; 1,28 |

Marevo only trembles behind the fire; what is in front of the fireplace, and the rest of the frame does not change. Clip steam sent to the user.
**17.11.2026, Ryzen: the price and view of the fire** (user's word Yes, "measure"). RTX 3080, Vulkan, trace GI.

- **Cost.** `scripts/perf-content.sh working-29 working-30 xardas temple fires harbour-night`,  1728 × 1117, A B B A:

| Place | p50 A → B, ms | Δ p50 | p95 A → B, ms | Δ p95 | The verdict of the test bench |
|---|---|---|---|---|---|
| `xardas` (23 tower torch) | 7,60 → 7,60 | −0,1 % | 8,67 → 8,49 | −2,0 % | at the threshold (quickly) |
| `temple` (48 temple-torch) | 7,98 → 7,98 | 0,0 % | 9,47 → 9,37 | −1,1 % | noiselessly |
| `fires` (fire, roast, fireplace) | 7,37 → 7,40 | +0,5 % | 8,47 → 8,46 | −0,2 % | noiselessly |
| `harbour-night` | 7,65 → 7,63 | −0,3 % | 9,04 → 9,14 | +1,0 % | noiselessly |

  Marevo adds 2–3 draw call to the frame; the price is not visible in the frame.
- **Type.** Same couples as on Mac (`.bench/haze-ryzen/`). Difference of neighboring frames over fire without haze → with haze: torch 5,5 → 10,2,  0,28 → 1,64, ordinary 0,95 → 1,44, wide fireplace 1,62 → 2,32; lintel before the furnace 0,00 → 0,00, angle of frame 0,40 → 0,40. No frame breakdowns.

## Acceptance

According to the clip of the couple "without a marsh | with a marsh" during the day with 2, 4 and 9 m and at night: the user’s eye, the mare is not visible on the stop frame. Fences:
- shift in the frame - a few pixels with 2–4 m, thin lines after fire do not break;
- the contour of the object before the fire is not smeared;
- outside the sprites, the frame coincides with the frame without a marsh;
- the price is in the noise on Mac and on the RTX 3080.

Checked: `gothic-vob-layer-test` (field and material analysis), the island run to Ryzen (`scripts/island.sh`, Linux assembly and route without Gothic) passed.

17.11.2026  Ryzen (Vulkan, tracing, GI): the fire haze works, the edge of the hut behind the flame is distorted, the frame does not break; price - in the spread of repetitions ([measurement](../../content/remaster/campfire/README.md#ryzen-view-17112026)).

Not checked: water and fog behind the haze, behavior at TAAU on Mac under camera motion, price Mac.
