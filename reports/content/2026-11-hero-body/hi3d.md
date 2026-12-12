# Hi3D: what does it do and how does it connect

2026-11-08, short-study before break. Hi3D — name Hitem3D. Model v3.0 came out in August 2026 year, voxel net 2048³ by company statement.

## He knows

- **Regimes:** picture or 2–4 of the type in 3D (front view is mandatory), relief, model cutting, coloring for printing.
- **Models:**  v3.0 (`quality` — 45 credits, `master` — 145), "Portrait"for people (v2.1, 25–45 credits).
- **Position:** the site has an A- or T-pose.
- **Grid:** via API the number of polygons is given, from 100 000 up to 5 000 000.
- **Formats:** glb, obj, fbx, stl, usdz, 3mf; PBR single-in.
- **No animation or skeleton in the generation.** There is no auto-rig or animation in the documentation, there is only a lead to a pose on the generation page. After generation, a hint pops up "Edit, build scenes, rig & more — keep creating with Agent". But on the Agent page, you only see the skills to type, and I didn't check the rig.  Tripo has a humanoid rig in the studio.
- **Ratings:** I didn't find v3.0 in 3D Arena. In a blind comparison top3d.ai for February 2026 Hitem3D was in the top three, then still on the list v1.5.

## Free plan

The account now has a free plan and 120 credits, which are two models v3.0 `quality`. Limitations of the plan:
- **you cannot download 3D models;**
- **several types of entry and the "Private"license are available by subscription only.** Without it, the model goes under CC BY 4.0, that is, public;
- commercial use is prohibited, stored up to 7 models.

Pro worth $9,95 month in the first year (discount 50%) and remove these restrictions.

## API and MCP

- **API** (`platform.hi3d.ai`) it works on separate resource packages 1 credit = $0,02and requires a key.
- **MCP:** official setting from the site - server `hi3d`, Streamable HTTP, `https://agent.hi3d.ai/mcp`, OAuth. Rights: `account:read`, `generation:create`, `task:read`. Server added to user configuration Claude Code (`claude mcp add -s user`). The OAuth entry is passed by the user through the `/mcp`. The list of tools is visible only after entering.

## Testing 2026-11-08

Users have allowed generation on a free plan under CC BY 4.0. Entrance - one view in front of B (`view-B-front.png`) variant: several views on the free plan are not available. Settings: v3.0 Quality, geometry and texture, A-pose. Write-off 45 credits, remain 75. The generation in the free queue took about 7,5 minutes.

![Top: B, Tripo in three types, Hi3D in one. Bottom Hi3D: three quarters, left, back, back three quarters](hi3d-body-v1.jpg)

![Faces: concept B, Tripo, Hi3D.  Hi3D face shot from screen shallowly, near 170 pixels](faces-concept-tripo-hi3d.jpg)

| | Tripo | Hi3D |
|---|---|---|
| Input | three-fold | front-view |
| Grid | 1 910 124 triangle | 2 000 000  1 015 735 vertices |
| Texture | 4096² | 8192² |
| Colour | in the viewer lighter and yellower concept | closer to the concept: dark shirt, dark olive pants, dirt on the legs |
| Clothing uniform | all parts, folds | all parts, sculpting sharper: muscles, folds, rivets |
| Back | rear view: tail, buckles | invented: the tail became a bundle, there are no buckles on the ankles, the shields behind are smooth |
| Face | handsome | stylized: elongated, narrow, eyebrows hang over, frown;  2b seems weak |
| Download | free-for-free | subscription-only |

Conclusion: Hi3D front is closer to the concept in color and sharper in shape, but the comparison is unequal. Hi3D he got one look instead of three, so he invented the back. Both of them had a different face from 2b.  Hi3D grid cannot be checked without downloading, that is, without subscription.

## Sources

- [FAQ API](https://docs.hi3d.ai/en/api/getting-started/faq), [price API](https://docs.hi3d.ai/en/api/getting-started/pricing), [MCP document](https://docs.hi3d.ai/en/mcp-tools) (there's an old address with Basic authorization)
- [Hi3D Agent, press release](https://www.gamespark.jp/release/prtimes/20260924/316107.html)
- [Running v3.0, 3Dnatives](https://www.3dnatives.com/en/hi3d-v3-2048-voxel-resolution/), [comparison of Hitem3D, Meshy and Tripo](https://www.3daistudio.com/blog/hitem3d-vs-meshy-vs-tripo-comparison)
