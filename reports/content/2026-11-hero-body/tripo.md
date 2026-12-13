#  Tripo Studio: Head and Hero Completely

2026-11-07. Sample at the request of the user. General settings: multi-picture mode, H3.1, PBR, 4K texture, lighting removal, visibility "Private". Price – 55 credits for launch.

## Head

Entrance: Concept clippings 2b - front and left of `ortho-2b`behind `concept-2b`.

![Top concept, middle Tripo with texture, bottom form without texture](tripo-head-v1.jpg)

- 1 874 477 triangles, 992 361 vertex, one solid mesh.
- The shape is cleaner than the Pixal3D standard: there are no deep furrows on the neck and cheeks, the strands, tail and both scratches are preserved.
- Color left the concept: skin is clean and pink, hair is golden. Face sharper and younger, eyes sculpted on the surface.

## Hero as a whole

Entrance: Types of option B — `view-B-front/left/back.png`, 887 × 1774 ([sheet](views-B.jpg)).

![Top Tripo: front, three-quarters, left, back, right. Below is the concept front, left, back, shape front and back, head. Boots in Tripo frames closed by viewer panel](tripo-body-v1.jpg)

- 1 910 124 triangle, 986 022 vertices. The same 1,9 million is now on the whole body, so the head is noticeably coarser than that of a single sample.
- **Hold on:** silhouette, proportions, A-pose, all parts of clothing, folds of pants, wrists and pads with rivets, buckles in the back. The right side, which was not at the entrance, was completed plausibly. Hands and fingers separated from the body.
- **Worse than a concept:**
  - face cleaner and more correct concept, similarity to 2b weaker;
  - hair stuck in large harnesses;
  - over the right ear stripe of skin color and lumps: the ear merges with the hair. There was no side in the entrance;
  - in the Tripo viewer, pants are yellower and hair is redder, but this is largely its (light "see File GLB").
- **For the game:** the net is not suitable as is, see below.

## File GLB

 GLB Exports with 4K Texture Passed Without Subscription and No Credit Write-offs, Though Button Marked With Crown. File - 67 MB, in git do not put: `~/.local/share/gothic-ai/content-sources/hero-body/tripo-body-v1/tripo-body-v1.glb`, SHA-256 `45b92770…59b39`.

![ GLB render in Blender in neutral light: hero, head front and right, basic texture](tripo-body-glb-blender.jpg)

| What | Value |
|---|---|
| Composition | one mesh, one knot, one material |
| Grid | 1 910 124 triangle, 955 032 vertices after welding the seams UV |
| Topology | one closed shell: 0 open ribs, 0 irregular. Clothing and body are one surface, there is no body under the shirt |
| Skeleton, animation, morph targets | no |
| Deployment | 305 islands, mixed in satin |
| Textures | color, roughness-metal, normal, everything 4096² |
| Size |  0,98 growth, stands at zero, the Y axis up. Model normalized: under the growth of 1,8 m, a multiplier of about 1,84 |

In Blender, the file is opened without errors. In neutral light, the color is closer to the concept than in the Tripo viewer: hair brown, pants dark olive, skin tanned. The viewer illuminates and warms the picture, so the color should be judged by the render, not by it. The face looks better, but it is cleaner and more correct 2b.

## Conclusion

How the standard of body shape and clothing is strong. The head in full growth Tripo loses, so the head and body is better considered separately. The model does not go directly into the game, and the project rule allows the generator only as a standard of head shape; body Application – User Decision.
