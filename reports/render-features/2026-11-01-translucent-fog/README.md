# The fog at a semi-transparent depth (1.11.2026)

## Previous state

`Renderer::draw` he drew translucent -- particles, translucent mesh, ghosts -- before the passage
fog. The passage of the fog (`shader/sky/fog.frag`) takes the depth from the z buffer, and the translucent does not write it.
So on the pixel of the particle lay the haze of what was behind it. In the sky, it's all the haze of the atmosphere:
`tr = 1`, light `dMax`. During the day it was brighter than the smoke itself, and the smoke drowned in it.

This is how the defect was found: the smoke of the port centers (M5, r5, [PR #637](https://github.com/kaifaty/GothicAI/pull/637))
in the afternoon, none of the six options were visible. Black opaque probe in `huts-north` at noon
the sky was closed on 0,013 and at night on the sky 0,125. The same shift to light was received by fire, magic and everything
translucent against the sky and the background.

## Change

- **New order of passages** (`renderer.cpp`):
  1. sun-moon;
  2. multiplier;
  3. water-fog;
  4. semi-transparent.

  Under water - as it was: the fog of air is not drawn, on top of everything goes `drawUnderwater`.
- **Mixing** (`Transparent`), **luminous** (`AdditiveLight`) and **ghosts** takes the fog of his
  depth from the same 3D table as the fog passage (`main.frag`, `fogOwnDepth`):
  - mixers and ghosts get `цвет·T + рассеянный свет`;
  - luminous `цвет·T`.

  How is scattered light considered:
  -  `zFogRadial=1` (default, VolumetricHQ) – a single scattering of `fogLut3D` without shading
    plus multiple `fogLut3DMs`, `T` transmission is also from `fogLut3DMs`;
  - for `zFogRadial=0`, one table.

  The regime is being transferred to `SceneDesc.fogQuality`. Tables are tied to 17 and 18 slots of materials.
- **Multipliers** (`Multiply`, `Multiply2`) they stay in the fog as before. It's deca
  surfaces, and the `2·src·dst` mixing cannot add haze in front of them. They have their own option
  fragmented shader `_m`, without fog.
- **Decals on the surface.** For mixing and luminous decals the result is the same: the fog of their depth
  surface-mist.

Price: One or two samples of 3D texture per semitransparent fragment. The mist passage is the same.

## Verification

**Shooting.** Four types of port from r5: `huts`, `huts-north`, `hole`, `backlit`. Everyone at noon and
at midnight, with a paired frame via 0,7 s Footage shot `capture_r5.sh` from PR #637 on Ryzen (Vulkan,
NVIDIA, 1280×720).

**Assemblies.** Two, and between them only this edit: `main` `0057f57bb` and the same with editing.

**Sets:**
- `harbour-life-8` — port without our smoke;
- `r5-k52` — the same smoke with the color of the tops 0: it only absorbs, alpha 52;
- `r5-g115a52` — grey 115.

**Metric** — [`fog_ab.py`](fog_ab.py). Black absorbs the same day and night, so it is
the light (that is in the light is only) changed by the light that is in the light.

### Covering the black probe

Median in the body of the plume: pixels, where at night the coverage ≥ 0,05. Values - noon/midnight, in brackets
attitude. The default fog (VolumetricHQ):

| View, background by smoke | edited | after |
|---|---|---|
| `huts-north`, sky-light | 0,013 / 0,125 (0,11) | 0,108 / 0,126 (0,86) |
| `huts`, sky-light | 0,019 / 0,104 (0,19) | 0,082 / 0,104 (0,79) |
| `backlit`, sky-light | 0,022 / 0,101 (0,22) | 0,089 / 0,101 (0,88) |
| `huts`, crown | 0,042 / 0,128 (0,33) | 0,084 / 0,126 (0,66) |
| `huts`, wall-roofing | 0,051 / 0,136 (0,38) | 0,063 / 0,135 (0,47) |
| `hole`, roofing in 30 m under smoke | 0,095 / 0,114 (0,83) | 0,104 / 0,114 (0,91) |

 `zFogRadial=0` is almost the same:
- sky-light: `huts-north` 0,10 → 0,87, `huts` 0,19 → 0,79, `backlit` 0,22 → 0,88;
- smoke-roof `hole`: 0,85 → 0,93.

The numbers are in [`fog-ab-hq.json`](fog-ab-hq.json) and [`fog-ab-lq.json`](fog-ab-lq.json).
The "before" assembly exactly repeats the r5 measurement made on the previous assembly.

After editing during the day, the probe still takes less than at night. This is a haze between the camera and the smoke in 15–30 m,
as in the same depth as in the opaque. It is most visible on dark walls `huts`:
they're standing at the same range, and the haze before the smoke is a noticeable fraction of their brightness.

### Smokeless footage

**Daytime** all four types are pixel-by-pixel `main`: no pixel with a shift greater than 2 levels.
**At night** shift 6–26 pixel 921 600 (c `zFogRadial=0` before 65). It's lights and sparks:
the luminous particles now fade in the fog of their depth, not the depth of the wall behind them.

Inside the smoke holes, a multiplier shadow looks `OWN_ROOF_HOLE_SHADE`. She hasn't changed either.

The first version of the editing also applied fog to the multiplier materials: extinguished the layer to a neutral color.
The shadow of the hole from this darkened at 3 level, and the blue haze inside the hole became warm
dark. Therefore, multipliers are left under the passage of fog.

### Gray smoke 115

Noon, brightness difference with smoke-free frame (`ΔY`, 0–255):

| View, von | edited | after |
|---|---|---|
| `huts`, sky-light | +2,6 | +0,3 |
| `huts-north`, sky-light | +3,6 | +0,8 |
| `backlit`, sky-light | +2,1 | −0,8 |
| `huts`, crown | +4,1 | +3,8 |

Added haze no longer makes smoke lighter than the sky. It is now different from the sky in brightness around
zero and read in shade: gray on blue.

Should it be darker than the sky (purpose of the M card5 from −8 up to −20) - the question of particle illumination (E1)rather
fog. The tone is the same at night: +1,6…+1,9.

**Staff list.** Noon. Columns: smoke-free, black probe before and after, gray 115 before and after.

![before and after](fog-ab.jpg)

There are no errors in game logs Vulkan.

## Notes

- **Multiplying particles against the sky** remain in the background.
- **Shading of a single scattering.** With `zFogRadial=1`, the translucent does not take shading
  single scattering roofs (and clouds in the rays). In the shadow, the particle gets a little more haze than
  translucent.
- **Drawing procedure.** Multiplier particles are now drawn before mixing mixes. It used to be
  oppositely. Sorting translucent in depth is not before editing or after.
