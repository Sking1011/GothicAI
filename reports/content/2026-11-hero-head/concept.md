# Hero's head concept, circle 1

2026-11-05. Three `image_gen` variants with a face texture pattern `HUM_HEAD_V18_C0`. Prompt – the common part of [`concept/prompt-common.txt`](concept/prompt-common.txt) and the string of variants (`prompt-A/B/C.txt`). Each option is made in a fresh thread Codex.  PNG source with JSON (prompt, thread, SHA-256,  `original texture HUM_HEAD_V18_C0` input) lie in `~/.local/share/gothic-ai/content-sources/hero-head/`, copy on dev-ubuntu verified by SHA-256.

![Top down: original; A - closer to the original; B — temple-side; C — crudely](concepts-1.jpg)

Top down: original, A, B, C. In each row, face, three quarters, profile, back of the head.

## Convergence with the design card

| Save | A | B | C |
|---|---|---|---|
| hair licked back without a prostration, short tail on a lace | yes | yeah, more disheveled | yes |
| hair color: dark blond with olive-gold strands | yeah, darker than the original | yeah, darker | lighter and warmer |
| squirt mustache mouth, only bristles in the jaw | no: beard all over the jaw | yeah, closer than anyone | no: beard all over the jaw, redhead |
| heavy eyebrows, thick eyebrows, squinting underhead | yes | yes | yeah, stronger than anyone |
| blue-gray eyes, not bright | yes | grey-green | yes |
| wide nose, wide cheekbones, strong jaw | yes | no: face is narrow | yes, too much: neck and jaw of a wrestler |
| forehead wrinkles | yes | yes | yes |
| narrow, clenched lips, corners down | yes | yes | yes |
| tanned winded skin, mud in folds | yeah, but cleaner than you need | yes | yes |

| What to avoid | A | B | C |
|---|---|---|---|
| handsome, "witch," scars | no | three scars on cheekbones "- 'healing" scratches' read as scar | thug |
| faceless middle-face | no | closer to the "typical severe hero" | no |
| baldness | no | no | ginger-beard |

Middle colors on the face: forehead A `#c2907b` (in the original `#c09679`), B `#b08a77`, C `#b38771`. Hair and beard are darker than the original (A `#392e23` top vs `#5c4b2d` top): their color is taken from the original, not from the concept.

## My choice

**A as a basis** — he'll be recognized as the Nameless. Two amendments:
- **bearded B**: beard and mustache around the mouth, jaw is open, it only bristles - like the original;
- **more dirt and less pink** skin: A cleaner than the card asks for.

Narrow face B and massiveness C do not take: the original broad-faced, but not a thug.

For sculpting, another type is needed - face and profile strictly orthogonal, with a neutral face. According to them, the MPFB model is brought to a shape: the generator draws a perspective, and the proportions are removed from orthogonal species.

**User decision (2026-11-05): received by A with a beard from B** — and then revised. The user likes it better B. His request: add A-strings to B so that the character is more like the original. Another note: the face A is too symmetrical, and on the 3D model it should be lively and uneven.

## Circle 2

Basis — B. From A are taken the bones of the face: wider cheekbones and jaw, heavier than the eyebrows, thicker than the eyebrows, wider nose, gray-blue eyes. Thin cheeks and B fatigue remain. Face is asymmetrical: left eyebrow is higher, the back of the nose is slightly shifted, one corner of the mouth is lower, the beard is cut unevenly. Of the three scratches, one or two are weak.

 `man.png` — B, `likeness.png` – A, `original.png` – texture of the original face, only for the purpose of matching the similarity. Prompt – [`concept/prompt2-common.txt`](concept/prompt2-common.txt) and option string:
- 2a — mostly B, with facial bones A;
- 2b — midway between B and A.

Types for sculpting, started from A, stopped before the result.

![Top down: original; B; 2a; 2b; A](concepts-2.jpg)

Top Down: Original, B, 2a, 2b, A.

| | 2a | 2b |
|---|---|---|
| similarity | the face is wider than B, but still closer to the B | closer: wide cheekbones and nose like A, forehead and wrinkles like the original |
|  B life: thinness, fatigue, disheveled strands | yes | yeah, a little less thin |
| bald-beard, stubble-jawed | yeah, three-quarters of the beard is a little wider | yes |
| scratches | weak-footed | two-footed |
| symmetry | noticeable: eyebrows and mouth irregular | weaker than asked |

My choice is **2b**: it has the most original and still retains character B. The generator holds symmetry even at direct request, so the irregularity of the face is set in the model.  MPFB has a group of `asym` parameters (eyebrows, eyes, nose, mouth, ears, jaw to the sides), and then manual fine-tuning.

**User decision (2026-11-05): accepted 2b.**

## Circle 3

2026-11-08. The Tripo 2b body in the game was not very similar to the original ([analysis](../2026-11-hero-body/references.md)). Reasons: thin and disheveled B variant, frowny face, wet strands instead of smoothly combed hair. The remake of 2026 year keeps the features of the original and is recognized immediately. The remake in the generator did not go, its features are described in words.

The base is A, its facial bones are closest to the original.  `man.png` - A sheet, `original.png` - `HUM_HEAD_V18_C0` (ESRGAN ×4, made anew `original_view.py`). What changes in A:
- hair smoothly combed back, lie on the skull, without broken strands, ears open;
- face calm, like the original: light squint, without frowning eyebrows;
- age around 33, without scratches;
- person slightly skewed.

Prompt – [`concept/prompt3-common.txt`](concept/prompt3-common.txt) and option string:
- 3a — beard with mustache original ([`prompt3-a.txt`](concept/prompt3-a.txt));
- 3b — short beard all over the jaw, as in a remake ([`prompt3-b.txt`](concept/prompt3-b.txt)).

![Top down: original, 2b, 3a, 3b](concepts-3.jpg)

| | 3a | 3b |
|---|---|---|
| smooth hair back, tail on lace | yes | yes |
| calm face, squint, eyebrows not reduced | yes | yes |
| wide face, heavy eyebrows, wide nose | yes | yes |
| beard | bald-beard, stubble-jawed; on the chin wider than the original | jaw-line |
| age | look 35–38 | look 35–38 |
| dustiness | skin is cleaner than the card asks for | equally |

Mid-coloured face: top of 3a `#3d3022`, 3b `#423426` (from the original `#5c4b2d`),  3a `#bc8972`, 3b `#b58972` (original `#c09679`). The hair is darker than the original. Hair color and dirt on the skin are set on the step of textures, not a concept.

My choice — **3a**. He is recognized as Nameless from the front and back, and the beard is like the original. 3b closer to the remake, but the beard on the jaw is his decision, not the original. The neck of both is thicker than necessary: when fitting the model, it narrows the skeleton Gothic.

**User decision (2026-11-08): accepted 3a.** Orthogonal views are made on the front and left for sculpting and Tripo.

Types for sculpting and Tripo — `ortho-3a`, front and left, prompt [`concept/prompt3-ortho.txt`](concept/prompt3-ortho.txt). Neck thinner than on the 3a sheet, as requested. The hair was redder than the hair 3aThe average color of the head is almost the same (`#423223` against `#3d3022`). Before Tripo, I will correct the tone of the strands: the generator already pulls hair into the red.

![Front and left](ortho-3a.jpg)

## Circle 4

2026-11-20. User request: person closer to original G2. The circle is started from scratch, the A and 3a sheets do not enter the entrance. Two tracks tested.

With samples - [`concept/prompt4-common.txt`](concept/prompt4-common.txt) prompt and line of variant.  `original.png` - Facial texture `HUM_HEAD_V18_C0` (ESRGAN ×4), `model.png` - upper row of [renderer](original.jpg), it takes the proportions. The traits are described from the original, not from the design card: age around 30, smooth skin, thin straight eyebrows, a small beard only on the chin, a vortex at the hairline.
- 4A - the original as it is, a clean face ([`prompt4-a.txt`](concept/prompt4-a.txt));
- 4B - he is after the colony: tan, dirt, greasy hair ([`prompt4-b.txt`](concept/prompt4-b.txt));
- 4C - original as it is, slightly stylized realism ([`prompt4-c.txt`](concept/prompt4-c.txt)).

Words only, no pictures at the (input user suggestion):
- 4D - the name of the hero and the game, without describing the features ([`prompt4-d.txt`](concept/prompt4-d.txt));
- 4D - the same short description of the features ([`prompt4-d.txt`](concept/prompt4-d.txt) + [`prompt4-e.txt`](concept/prompt4-e.txt)).

Each option is a fresh thread Codex.  PNG source with JSON is in `~/.local/share/gothic-ai/content-sources/hero-head/`.

![Top down: original 4Ah 4B 4B 4G 4D](concepts-4.jpg)

| | 4And | 4B | 4V | 4G | 4D |
|---|---|---|---|---|---|
| wide-square face, low forehead | yeah, fuller than the original | yes | yeah, but plump | no: narrow, model cheekbones | no: narrow |
| age near 30 | 33–35 | near 40 | near 30 | 35–38 | near 35 |
| slender straight eyebrows, calm look | yes | yes | yes | no: frowny | nearly |
| blue-eyed | yes | no: brown | yes | no: green and brown | yeah, brighter than you need |
| chin-only beard, streak of bristles across jaw | yeah, a little wider | wide-and-red | yes | yeah, but the mustache is long | yes |
| hair: olive-blond with gold strands, vortex at the hairline | yes | yeah, darker | yes | no: light blond, lush | lighter |
| shoetail | yeah, sticking out his brush | yes | yeah, ball | no tail | yes |
| it's called the Nameless | yes | yeah, but older | yeah, but doll-like | no | no |

What the circle showed:
- **The generator takes only the sample from the face.** On the name of the hero, he draws a typical handsome man with a beard in Russian (4G 4D): face narrow, cheekbones high. Description of the devil returns the beard and tail, but not the face.
- **With samples, the face is wider and fuller than the original** (4Ah 4)B: The width of the sweep still leaks, and my "flat full cheeks"enhanced.
- **Tail drawn from an old model triangle**: sticks back with his hand, not on his neck.
- Styling (art4) B gives a plastic doll, the colony's mud (4B) aged ten years and has lost the color of his eyes.

My choice is **4And as a base**, with one circle of edits: cheeks and neck dry (face wide in bone, not full), tail lies down the neck, beard already - as on texture. The mud and tan of the colony is on the step of textures, not in the concept.

**User decision (art2026-11-20): the basis - 4B**, but make the face less symmetrical: it doesn't look like a living person now.

## Circle 5

2026-11-20. Samples `man.png` sheet 4B `original.png` - texture of the face, only for reconciliation. Prompt [`concept/prompt5-common.txt`](concept/prompt5-common.txt) calls mirroring the main problem of the sample and paints irregularity in the features: eyes, eyebrows, nose, mouth, beard, hairline, ears, jaw, skin; head in front slightly turned and tilted. Gray-blue eyes and age are also returned 30–33.
- 5A - neutral face for sculpting ([`prompt5-a.txt`](concept/prompt5-a.txt));
- 5B – a dry half-smile at one corner of the mouth ([`prompt5-b.txt`](concept/prompt5-b.txt)).

![Top down: original 4B 5Ah 5B](concepts-5.jpg)

![Anface is big 4B 5Ah 5B](concepts-5-front.jpg)

This time the generator gave irregularity: eyebrows at different heights, one eye is narrower, the vortex falls to one side, a mole on the cheek, tan spots, the beard is cut irregularly, the head is slightly tilted. V 5A half smile and a raised eyebrow add more life to your life than the irregularity itself. The eyes came out gray-green, closer to the original than brown 4B. The hair is more stained and stained than the hair 4B, the tail's still sticking back.

**(2026-11-20): Unevenness is needed, but the face must be neutral**, without raised eyebrows and tense muscles: the sheet goes into a model on which facial animation is pulled.

## Circle 6

2026-11-20. Samples `man.png` sheet 5Ah `original.png` - face texture for reconciliation. Prompt [`concept/prompt6.txt`](concept/prompt6.txt): resting posture, like a face scan (eybrows, eyelids, lips and jaw are relaxed, head is strictly straight), and irregularity is only in bones, tissues at rest, hair and skin. Along the way: hair closer to the skull, tail down the neck. Two takes of one prompt 6And 6B.

![Top down: original 5Ah 6Ah 6B](concepts-6.jpg)

![Anfas 5Ah 6Ah 6B 6In the mirror](concepts-6-front.jpg)

Both takes are almost the same. Face at rest, head straight, tail lies on the neck, hair fits. The roughness remained, but weaker than in 5A: visible in comparison 6And with his mirror - hairline and vortex, shape and height of eyebrows, mole, bluster on one cheek, back of nose. V 6b b b brows slightly lower and closer to the eyes, the look is heavier; in 6And the face is more relaxed. My choice — **6And**. The rest of the irregularity is reached in the model: `asym` MPFB parameters and manual fine-tuning.

**User decision (art2026-11-20)adopted 6B.** Next are orthogonal views in front and left for sculpting.

The kinds for sculpting `ortho-6b`front and left, prompt [`concept/prompt6-ortho.txt`](concept/prompt6-ortho.txt)sample - sheet 6B.

![Front and left](ortho-6b.jpg)

The face is the same as the face 6B, rest, head straight, features in both views on close horizontals. Deviations from 6B:
- tail longer: up to the shoulders instead of short. Length comes from the leaf 6B;
- ginger-than-red 6B: the generator pulls hair into red again, the color is set at the step of textures according to the original;
- on the skin a small mesh-"crakelyur" - an artifact of the generator, in the texture is not transferred.
