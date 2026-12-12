# Xardas' head and groom (`NONE_100_XARDAS`) on the piplin ICT-FaceKit

## Goal and acceptance criteria

- Transfer `NONE_100_XARDAS` to the universal 100% MIT Pipeline **Tripo 3.5 (`v3.5-20261108`, `full` + `bald`) → ICT-FaceKit (51 ARKit blendshape) → Blender 5.3 Hair Curves → GRM2 + dynamic 4-zone wrinkles**, retaining the recognizable image of an elderly necromancer from the Gothic 2:
  - lean-aged face with eagle nose and deep wrinkles (`--wrinkle-age 1.35`);
  - pale icy eyes of a necromancer with corneal refraction and eyelid shadow (`--eye-style pale`);
  - short combed back elephant-silver gray with bald spots and a flat edge of the neck (without tail, `kind=0`, `guides=0`, 0 cost GPU physics, 0 ear intersections);
  - gray-pointed V-beard, horseshoe mustache without the center of the upper lip, cant over the jaw and thick eyebrows (`--beard-style goatee`, `SkinAttached`).
- Check in the tower of Xardas (point torches) and in the midday sun of Khorinis (`NW_CITY_MERCHANT_TRADE_04`) in neutral and facial expressions (`S_ANGRY`, `S_FRIGHTENED`).

## Result (v4, adopted 2026-12-05)

- Build: `xardas-head-1` is connected to the `working-42` workset with `PC_HERO` (`~/.local/share/gothic-ai/content/`).
- Fit ICT-FaceKit: `BALD->FULL` face top `0.50 мм`, median NRICP error on face `0.28 мм`.
- Groom `head.groom`: `86 137` strands (`38 000` static strands of scalp/back of the head + `3 309` gun strands + `30 838` beard/eybrow strands + `13 990` bristles in the jaw, `20.4 МБ`, `0` discarded under the neck cut).

![Xardas Tower and the back of the head](xardas-v4-tower.jpg)

![The Sun of Khorinis and facial expressions with wrinkles 1.35x](xardas-v4-sun-expr.jpg)

## Artifacts out git

- Working source (Tripo 3.5 `full/model.glb` 151 MB `bald/model.glb` 140 MB, `raw.npz`, 4K bake, `hair_curves_groom.blend`): `~/.local/share/gothic-ai/mpfb/work/xardas-ict/`
- Staging-part: `~/.local/share/gothic-ai/content-staging/xardas-head-1/`
- Active gaming content: `~/.local/share/gothic-ai/content/` (`enabled.json` → `working-42`, `characters/xardas/`, `materials/head_xardas/`)
- Verification control personnel v1–v4: `.bench-out/xardas-verify-v{1,2,3,4}/`
