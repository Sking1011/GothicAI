# Live generation of the image of achievement, 2026-10-28

Checking the [`feat_art.py`](../../../server/src/gothic_ai/feat_art.py) module at present `codex exec` (codex-cli 0.164), Mac:

```
GOTHIC_AI_DATA=<папка> uv run python -m gothic_ai.feat_art draw live1 "an empty wolf pelt hanging on a wooden fence post"
```

One try, 57 from launch to finished files. Processing: mascara - 24% area, accent - 0,7%, the plot in the source was occupied by 79% side. Border checks passed.

- [`engraving.jpg`](engraving.jpg) — print 512 px;
- [`icon.png`](icon.png) —  128 px toast icon in general frame;
- [`prompt.txt`](prompt.txt) — squat `image_gen`.

What you can see: an empty skin on a pole, not a dead wolf, as in the first sample of 2026-10-27 - literal `emblem` and the ban on blood in the style block work. The emphasis lay on one (detail rag cloth). Line weight, paper and frame coincide with emblems of categories of set v1.  128 px: The skin and pillar are read.
