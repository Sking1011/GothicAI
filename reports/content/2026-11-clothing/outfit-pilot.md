# Pilot of the hero's outfit on a new skeleton

2026-11-09.  3 [modern-skeletal](../../engine/2026-11-modern-skeleton/README.md#plan-for-optional-1--2) step and step 3 [plank](README.md#plan). The hero's body is already in the game on the MPFB Riga (step 1 accepted by the user 2026-11-09). Body build - B from [figure-study](../2026-11-hero-body/anatomy.md): 0,75 muscles, weight 0,6. It was in the accepted clip.

## Goal

The hero in his starting clothes from the concept 3 ([concept](../2026-11-hero-body/concept.md#circle-3)). Each item is a separate model on the naked body of MPFB, skinned on the same rig. Things sit in any animation, and the free valve later swings on spring bones.

**What's the switch.** In Gothic, this outfit is painted directly on the "naked" body of `HUM_BODY_NAKED0`: the hero without armor ([original](../2026-11-hero-body/original-outfit.jpg)) and all people without armor walk in it, and different body textures change only the skin. So the pilot's switching `HUM_BODY_NAKED0.MDM`. In one record, there is a body with closed areas removed and six things, each on its own material. The real naked body remains a separate unloading, and the assembly of the parts (2 [slots](../2026-11-equipment-slots/README.md#5-steps-and-acceptance) step) will take it then.

## Things

| piece | material | middle-coloured | layer |
|---|---|---|---|
| sleeveless: lace on the chest, torn openings and shoulders, up to the hips | wool orthose | `#282523` | overbody, under belt |
| pants: loose, packed over boots | flat-lined | `#3b352a` | over the body, under knee pads, shields and lapels |
| belt: iron buckle, front valve to mid thigh | belt skin 3,5–4 mm, valve 1–2 mm | dark-brown | sleeveless |
| wrapped: rivets, light edge | skin 3–4 mm | dark skin, raw | forearm-skin |
| knee pads and tibia shields: rivets, strap with buckle at the back | hard-skin | dark-skin | pants-up |
| boots: lapels | skin, suede lapel | dark skin, brown lapel | pants-up |

Colors are taken from the original as required by the rules of their content. Middle colors are from the 3 concept, they are already checked with the original.

## Work completed (2026-11-11)

The user asked if the body was ready for the game; the answer "was"no: the hero is naked, the body goes to all men without armor, in the game it is not checked. On "Yes, Prepare the Body" three things are done: the outfit is brought to a view from the game, the body is given to one hero, the outfit is removed in the game in poses and movement. Nothing is put into the working content: it is decided by the user by clips.

### The body is only a hero

In Gothic 2, the hero’s clothing is not a model, but a variant of the 9 texture of the total naked body `HUM_BODY_NAKED0` (`BodyTex_Player`); other men without armor options 0–3 - naked torso of different skin colors and pants. Therefore, the body with the outfit is recorded by its model `HUM_BODY_HERO.MDM`, and the table of rigs received a section:

```json
"bodies": {"HUM_BODY_NAKED0": {"9": "HUM_BODY_HERO.MDM"}}
```

The engine (`Npc::bodyVisual`, `Resources::bodyOfVariant`) draws this model instead of a common body, when `Mdl_SetVisualBody` calls this variant. The rest of the men without armor remain with the base's body. With `--no-render-rig` or broken rig, there is no substitution.  Gothic armor still replaces the whole body: it is a solid model on the skeleton of Gothic, under it the former hero is the same ([frame](#in-game)).

The number of the variant is found on the textures of the base and confirmed by the game: with the 8 variant (Gothic 1 hero’s clothes), the hero remained original.

### Assembling the outfit

[`outfit_build.py`](../../../scripts/content/hero_body/outfit_build.py) builds all things in Blender over the body of the riga; nothing is done with your hands, so the outfit is reassembled by one team.

- **Fabric** (pants, sleeveless) - the shell of the auxiliary grid MPFB, carried away from the body, then a simulation of tissue Blender. From the upper edge of the knee down, the pants are fixed on the leg: there they are tightened under the knee and shield, and the free thigh hangs over this line with a fold.
- **Skin** (belt, handcuffs with a rope, straps, shields, lapels) - tapes `Tube`: flat grid, each top stands on the beam from the axis of the limb to the surface below it plus a gap. Radii smoothed and do not go under the surface: the skin is hard. The tapes are UV material-scale.
- **Cutouts** — `carve`: the ribs are divided where they cross the cutout curve, so the edge goes along the curve, not a step along the whole edges. So made the gate with a cut, openings (by the share of weight of the bones of the hand in the skin), oval knee, plate shield, rounded corners of the valve.
- **Geometry:** lace of the cut (straps between the edges, one on top of the other), frame buckle with tongue, strap buckles, 60 rivets with low domes.
- **Boots** — their own: MPFB sock without fingers and the shell of the shin, the sole flat with the rent. The MPFB shoes in the game were read with shoes.
- **Libra.** Soft things take the weights of the nearest skin, with twisting bones. Hard - their own: shield, its straps and lapel entirely on the lower leg, knee strap with 0,65 tibia and 0,35 thigh.
- **Skin under things** removed in [`mpfb_export.py`](../../../scripts/content/hero_body/mpfb_export.py): the skin point is closed if the thing is normal in 6 cm. The chest in the cut and shoulders in the hole remain.

Grabbley:
- Auxiliary net MPFB in places farther from the skin than leather tape "skin + gap": the fabric protruded teeth through the straps. Tapes on the legs and shin are built over the pants, not over the skin.
- The fabric, first freely fallen, and then pressed under the shield, is torn by folds. Under the hard stuff, the fabric is fixed to a simulation.
- At the edge, which the curve crosses twice, the cutout left a serrated mark: the crossed faces are first cut into triangles.

### Materials

[`outfit_tiles.py`](../../../scripts/content/hero_body/outfit_tiles.py) it makes six tiles without a single downloaded file: linen, coarse wool, leather, raw, suede, iron. Relief - a field of heights in millimeters (strands of linen weaving, grain and folds of skin, pile, traces of a hammer), normal - its real slope on the scale of the tile: 1024 pixel on 35 cm. The middle color defines the thing (the colors of the 3 concept, verified with the original), the tiles add only the scatter around it.

| tile | stuff | mid-tilt | roughness |
|---|---|---|---|
| flax | pants | 15° | 0,90 |
| wool | sleeveless | 22° | 0,95 |
| skin | belt, valve, boots, armbands, knee pads, shields, straps | 14° | 0,62 |
| raw | slack, lace, lace | 9° | 0,78 |
| suede | lapel | 8° | 0,92 |
| iron | buckles, rivets | 2° | 0,60, metal |

### Recording

Body with outfit - 56 thousand triangles: body 10, sleeveless 15,  12 pants, 5 boots, 5 knee pads and shields, 2,5 rivets, the rest 6. `mpfb_write.py` writes the model and materials into a separate folder, [`body_install.py`](../../../scripts/content/hero_body/body_install.py) pours it into the content folder with other content: merges `models.json`, `render-rigs.json` and `materials.json`, the rest does not touch.

Reassemble (body working folder – `~/.local/share/gothic-ai/mpfb/work/body/<прогон>` with `body.blend` run `RIG=1`):

```bash
export BLENDER_USER_RESOURCES=~/.local/share/gothic-ai/mpfb/blender
blender -b <прогон>/body.blend -P scripts/content/hero_body/outfit_build.py -- <прогон> trousers,boots,vest,belt,flap,bracers,guards
blender -b <прогон>/outfit.blend -P scripts/content/hero_body/mpfb_export.py -- <прогон> <база>/models/HUMANS.MDH.json
uv run -q --with numpy --with pillow python -I scripts/content/hero_body/mpfb_write.py <прогон> <база>/models/HUMANS.MDH.json \
    <база>/models/HUM_BODY_NAKED0.MDM.json <кожа MPFB middleage_lightskinned_male_diffuse.png> <папка записи> $PWD
python3 scripts/content/hero_body/body_install.py <папка записи> <папка контента>
```

## In game

Test folder – a copy of working content plus body: `~/.local/share/gothic-ai/content-tests/hero-outfit-4`. Three scripts on one folder:

- [`hero-outfit.bench`](../../../scripts/bench/hero-outfit.bench) — new: shots close, running with a turn, sit and lie down on the ground, on your knees, slope, roll with a sword, bow, armor over;
- `hero-body-naked.bench` — shots around, step, run, raised hands, punch; the same script on working content gives a pair of "original | ours";
- `hero-rig-audit.bench` — sneak, tilt, two-handed, chair, cauldron, anvil, alchemist's table.

What you can see from the frames and clips (Mac, 1920 × 1080, noon on the market):

- **Substitution.** The hero of the new body in the outfit; (`ITAR_Leather_L`) – former Gothic body in armor. There was no other man without armor in the frame: the fact that he remains with the base body was checked by a table test and by code, not by eyes.
- **Type.** The outfit reads like on the concept: dark sleeveless with lace, belt with buckle and valve, wrists with rivets and light rod, knee pads, shields with straps, boots with lapels.
- **Movement.** Step, run, turn, hands up, one-handed and two-handed, sneak, lean to the ground, roll, bow, pot, anvil; sitting and lying on the ground, on my knees. Clothing goes after the body, skin through the fabric and straps through the fabric in the footage are not visible. Watched footage of clips and enlarged breast clippings and bent legs; I didn't take every position.
- **The price of the frame.** On the `hero-body-naked` takes, the median of the 31 ms frame at the original and 32 ms at the new body. This is not a meter: the record itself holds 30 frames per second. `perf.sh` never-start.
- **Not in the frame:** alchemist's chair and (table screenplay camera was in the wall,)jump not (included in the frame sample).

Clips and frames - on storage: `/Volumes/shared/gothic-ai/hero-body/2026-11-11-outfit/` (`outfit-vs-original.mp4`, `outfit-poses.mp4`, duplicate test benchs, recorded body folder).

## Acceptance

The user's eye on clips from the game: "the original | is ours" on step, run and strike and outfit in poses. We don't take the stop frame.

## Installation in working content (2026-11-11)

Video user `outfit-vs-original.mp4` and `outfit-poses.mp4`: "Yes, put it in the game".

**The price of the frame.** `perf.sh market`  Mac, `build-perf` build, two repeats, pairs "original - new body" and back. Only the content folder is different.

| body | repeat | personnel | frame, median ms | 95 % ms | hero animation, MS |
|---|---|---|---|---|---|
| original | 1 | 60,8 | 15,90 | 20,39 | 0,085 |
| original | 2 | 68,1 | 14,67 | 16,83 | 0,078 |
| new | 1 | 63,0 | 15,36 | 18,72 | 0,087 |
| new | 2 | 46,1 | 20,94 | 33,79 | 0,086 |
| new | 3 | 50,9 | 17,77 | 23,91 | 0,094 |
| new | 4 | 54,5 | 16,82 | 26,89 | 0,079 |
| original | 3 | 52,4 | 16,53 | 27,98 | 0,053 |
| original | 4 | 52,3 | 17,29 | 31,39 | 0,043 |

The conclusion is honest and modest: Mac was busy with other sessions at this time, repetitions of the same body diverge on 2,6 ms, the second repetition of the new body is disrupted by extraneous load (time grew by the end of the run).  0,5 ms threshold on such a machine is not distinguishable. There is no difference beyond noise: the medians of the new body without a broken repeat are 15,4–17,8 ms, the original is 14,7–17,3 ms. The zone of animation of the hero, which includes the calculation of the rig, differs less than on 0,01 ms. No slow-motion machine: `perf.sh` booth on Ryzen doesn't have this content folder.

**What's put.**
-  `working-14` = `working-13` working kit plus a portion of `hero-outfit-4` (14 materials of outfit and leather). The rest of the set files match with `working-13` bytes per byte; collision caches and shards of tables, drawer and barrels moved from `working-13`, `stale_caches` check clean. On `building_set.py enable working-14`.
- Model: `body_install.py <content-staging/hero-outfit-4> <content> --models-only` — `HUM_BODY_HERO.MDM`, `HUM_RIG_MPFB.MDH`, table `render-rigs.json`. Without materials in the folder, the installer does not put the model.
- Previous `models/` and `enabled.json` – in storage `before-install/`.
- Check after installation: `hero-body-naked.bench` on working content - the hero in the outfit on all frames, in the game log collected (`render rig HUM_RIG_MPFB: 65 bones, 1 meshes`), there are no reports of unfound textures.

**Who is putting together the next set of work**, takes a portion of `hero-outfit-4` along with the rest of the `enabled.json`. Without it, the model will remain, and the texture will not: things without texture engine does not draw.

**Recoil:** `building_set.py enable working-13` and get out `models/` three body files and their lines in `models.json`return `models/` from `before-install/`.

**Where there is no body.** Needs a partition engine with `bodies` (in `main` with #1212). The launcher game on Mac is assembled from the main repository folder; 2026-11-11 it was on an old branch with an assembly from 2 in November - no render skeleton at all. Personal installation on Ryzen receives Mac only `materials/` and `meshes/`There are no models or animations in it.

## What is not and what is not verified

- **The body's under the armour.**  Gothic armor returns the old body and its proportions. New body visible while hero without armour. Armor on a new skeleton - a separate job ([slots](../2026-11-equipment-slots/README.md)).
- **Stairs, swimming, death not removed.** Clips of the stairs take the hero away from the camera, the position of swimming on land leads the camera into the wall, the clip of death under the "immortality" of the test bench does not hold. These poses are only verified by transfer calculations on Gothic ([skeleton](../../engine/2026-11-modern-skeleton/README.md)) clips, without clothes.
- **There is no automatic "skin-through-clothes" check.** Reception on the game's personnel. The skin under the things is removed, so only the edge can appear: openings, incision, wrist.
- **The valve and hem don't swing.** The valve is skinned on the pelvis and thighs. Spring bones are the next step of the clothing plan.
- **No ripped edges.** On the concept of the openings and shoulders sleeveless torn; it's a rough edge, but not a ragged edge.
- **Heelless boots and stitches**, sole-roof.
- **Body skin and head** previous: MPFB skin with a color around the neck of the head Gothic, head Gothic.
- **Materials in the work kit.** `building_set.py enable` substitute `materials/` whole-- `models/` no touch. Therefore, in the working content, the materials of the outfit should be part of the set (`compose`), and the model and table of rigs puts `body_install.py`. If the set is assembled without this part, the model will remain, and its textures will disappear - things without texture the engine does not draw.
