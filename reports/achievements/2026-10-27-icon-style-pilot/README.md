# Pilot of the style of achievement icons, 2026-10-27

The task is to choose a single style of images of achievements ([achievements.md](../../../docs/achievements.md#image)). The generation was going through headless `codex exec` with `image_generation` (codex-cli 0.164): three at the same time, one call per picture, in response only the path. Prompts wrote Claude, Codex images did not evaluate. All right 31 generation (sample 16 and 14) passed on the first attempt, each took 46–59 s

File composition:
- `iteration-N.json` — exact style blocks, common block and plots (`emblem`);
- `run.py` — generation, `sheet.py` - sheets;
- `iteration-N-512.jpg` — engravings (reduced for git);
- `iteration-N-96.png` — icons in real 96 px in a toast layout on a dark background.

Full-size PNG 1254×1254 lay down: `/mnt/shared/gothic-ai/achievements/2026-10-27-icon-style-pilot/`.

## Iteration of 1: Four Styles × Four Achievements

The test in front of the pilot ("empty wolf skin") generator drew a dead wolf with bloody tracks. After it, prohibitions (blood, faces, text, frame) were added to the general block, centering and the requirement of readability in the 96 px. In the pilot, all 16 stories came out literally.

| Style | 512 px | 96 px |
|---|---|---|
| Xylography | It looks like a chronicle best | Objects are read, two-object scenes are worse |
| Wax seal | Beautiful, associated with the brand "Letter" | Worst of all: red on red, relief disappears |
| Miniature manuscript | Colored, warm | Reads well, but closer to faceless fantasy asset |
| Silhouette mascara | Graphic, poorer | Best of all, but in the scenes the shapes merge |

User solution: woodcut, second iteration - with bolder lines and large black masses.

## Iteration of 2: Fat xylography

Three lines were compared: the iteration xylography of 1 as a reference, "fat xylography" (wide stylus, shadows - solid black masses, etc. inside only rare wide slots) and "linogravure with a white line" (shape - white slots inside the black). Added two new subjects, chest and broken shackles, to check whether the style is held on other items.

In the present 96 px:
- **Fatty woodcut** read in all six: the wolf's footprint is now visible immediately, the sword is thicker, the gate and the chest are more contrasting. At the same time, the hand of the carver and the nature of the chronicle are preserved, the hands remain with the hands.
- **linogravure** gives the strongest contrast in single objects (footprint, cup, shackles, gates). But the hand in "Given and survived" became a black spot, at the gate disappeared halberd. Together, the icons look like dark blots, closer to a stamp or tattoo.
- The red accent on one detail is held in all 18 images and connects them into a family.
- The edge of the frame in different pictures are (different alehbard at the gate almost touches the edge). Fields align processing: content framing and total indentation.

Recommendation: fatty xylography. The user approved it.

## Iteration of 3: a style set v1

The set lies in [`server/src/gothic_ai/assets/feats/`](../../../server/src/gothic_ai/assets/feats/), the generation and processing makes [`scripts/feat_art.py`](../../../scripts/feat_art.py), the device is described in the [achievements.md](../../../docs/achievements.md#image).

**Processing.** The item is framed by content and placed in the center on the 76% side. The tone is translated into the ramp "ink → parchment": the upper threshold is taken from the tone of the paper of the picture itself, so the stains of the generator on the parchment go away. Red accent stands out in saturation and hue warm (parchment itself is reddish, so one difference of channels is not enough). On top of everything lies the same grain of paper. The icon is the same engraving, slightly larger, in the frame "thick line of carcass, lumen, thin line" as in the printed board.

[`kit-pilot-processed.jpg`](kit-pilot-processed.jpg) — six pictures of the second iteration after processing: engraving and icon 96 px in the layout of the toast. The scattering of fields and paper tones is gone.

**Samples for `-i`** — chest and shackles after processing: pure black masses, wide slots, small accent. The wolf trail is not taken because of the spot dirt, the gate is because of the halberd at the edge, the cup is because of the hand that the generator would repeat.

**Category emblems** generated with samples already — [`kit-categories.jpg`](kit-categories.jpg). All eight passed on the first try, each taking 53–106 s a. The chest and shackles in the new plots did not pass, the weight of the line, paper and accent coincide with the pilot.  96 px reads everything; they are the weakest of all scales, they have thin chains. [`kit_sheet.py`](kit_sheet.py) leaf-pool. Generator source and plots are in storage: `/mnt/shared/gothic-ai/achievements/2026-10-27-style-kit-v1/raw/`.
