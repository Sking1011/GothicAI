# Beard, mustache and hair bristles

2026-11-11. The user took the form of [hair-strand](groom.md) and pointed to the beard: "strange artifacts". Here is where they come from: the beard, mustache and bristles of the 3a hero with hairs, the same way as the hairstyle. Render - Cycles, the standard of view; the beard is still in play.

## Where artifacts come from

The beard was [shell](../2026-11-hero-head/skin/beard_shell.py): a replica of the triangles of the skin of the lower face, raised to the surface of the beard of the generator model, with the model color and the alpha neckline.

- **Dark torn lines on the cheeks and around the mouth** — lens. It stands above the skin at 0,6–1,2 mm, the edge is cut by alpha at the threshold, under the edge - a gap and a shadow.
- **Gray "dirty" on the cheeks and jaw** — the bristles of the model, painted in color: it lay in the map of the skin, and on the shell above it.
- **Flat blurred spot instead of beard** — the shell has no hairs, only the color of the model, and it is blurred in this place.

It is not repaired by the editing of the shell: the bristles and beard are hairs, not the surface.

## The standard: how the beard grows

| What | Number | Source |
|---|---|---|
| Thickness, cheek | 20–80 hair² | [keratin.com](https://www.keratin.com/hair-biology/beard-hair-biology-structure-density-growth-rate), [Thieme](https://www.thieme-connect.com/products/ejournals/pdf/10.1055/s-0041-1739248.pdf) |
| Thickness, chin | 70–120 perch² | there |
| Thickness, upper lip | 80–110, mid-to-mid- 150 | there |
| Growth | 0,3–0,5 mm day-to-day | there |

The bristles of the concept – 2–3 mm, that is, about a week; beard - 1–1,5 cm. The hair of the beard is thicker and stiffer than the hair of the head and curls; the thickness in the sources with the number could not be found, taken 0,09–0,11 mm.

## Implementation

[`beard.py`](../../../scripts/content/npc/hair/beard.py), numpy. The entrance is what the pipeline already measures; no hands.

- **Where it grows and how dense** — skin map taken from the generator model. Red skin, brown beard, bristles between them: the difference between red and blue on the bare skin of the 73 hero, in the beard 34. Share of path from skin to beard – the proportion of hair in this place. Naked skin measured on the cheeks and nose, beard - where it was shown indentations.
- **beard or bristles** — indentation of the model's beard above the skin (`disp` from `beard_shell.py`): up to 3 mm - bristles, from 5,5 mm - beard. The length of the beard hair – 1,8 indentation so that the hair reaches the measured surface at an angle.
- **Mustache** — stripe between nose and mouth on top of lips and nose of net MPFB. They're all the same ([`template_points.json`](../../../scripts/content/npc/template_points.json)). The hair of the mustache goes from the middle to the corners of the mouth and ends at the edge of the lips.
- **Growth**: down and a little forward, with a scatter. The hair is under 35–65° to the skin, the beard is under 22–42° and bends down. The beard hairs are assembled in bundles of seven and curled.
- **Nostrils and mouth** dark, but no hair: the place in front of which the skin is in 4 mm is not considered.
- **Skin under hair** — `skin_shaved.png`: the painted beard is removed, in its place the skin color around. Shade left: 30 % under the bristles, 70 % under the beard. Without this, the painted bristles under real hairs are read mud.
- No hair goes under the skin: points are checked by a cloud of skin points with normal.

[`groom_render.py`](../../../scripts/content/npc/hair/groom_render.py) takes several sets of strands (`--groom`) and shoots three close-ups: `beard`, `beard_q`, `jaw`.

## Testing 1

![Concept, generator model, our head](beard-3a-likeness.jpg)

![Anfa, three quarters, profile and three close-ups](beard-3a-views.jpg)

12 445 hairs: 5 167 beard 1 027 mustache, 6 251 bristles; 12 hair-point. Length: beard - median 9,3 mm, up to 24 mm; bristles - 1,6 mm. The generator operates 15 seconds.

What do you see:
- there are no seams and torn lines: there is no shell, hairs grow from the skin;
- beard and mustache are read with hairs, the edge of the beard is loose, the bristles thinner to the cheekbone;
- beard is lighter and redder concept, the mustache of the concept thicker and heavier;
- the concept has hair under the lower lip, we have a rare bristles: so on the model of the generator;
- the hair on the neck ends higher than the concept.

## Outstanding work

- **The old beard is in play** — shell. The hair will come along with the hair strands (step 2 [path](quality.md#what-do-i-suggest)); 12 hair points are taken with the aim of playing.
- Hair color - the same three numbers in the render as the hairstyle, plus a shift in shadow for the beard and bristles; not removed from the concept.
- Bukenbards are short hair hairs; bristlestick.
- Hair binding to facial expressions: the root knows its skin triangle, but it is not written in the file yet.
- A map of the skin without a beard is needed only with hairs: from afar, where there will be no hairs, the former map will remain.

## Commands

```
W=~/.local/share/gothic-ai/mpfb/work; S=scripts/content/npc; O=$W/groom3a/<круг>
python $S/hair/beard.py $W/skinc3a/uv.npz $W/regc3a/groups.npz $W/regc3a/views.json $W/skinc3a/b4/skin.png $W/skinc3a/k10/beard.npz $S/template_points.json $O
blender -b $W/regc3a/c1/reg_sub.blend -P $S/hair/groom_render.py -- $W/regc3a/views.json $O/skin_shaved.png $W/groom3a/g15/groom.npz $O s \
  --groom $O/beard_groom.npz --eye $W/skin3a/eye_dark.png --views front,quarter,profile,beard,beard_q,jaw
```
