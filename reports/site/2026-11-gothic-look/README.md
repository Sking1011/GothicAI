# Site: The spirit of the colony

First redesign of the site (PR #886) was neat, but the user said: "Looks like a site", from
the pages should blow Gothic and Colony. This note is the idea of pictures and how to take them.

## Goal

Opening the page, a Gothic fan in a second recognizes the world: the valley under the Barrier, camp by palisade, the people of the colony.
The average visitor sees the dark rough Middle Ages, not the dark theme of the site. The text is read in the same way,
as it is now, and the check-out part of the page (clip, conversation, recordings) remains the main one: pictures give the mood,
proof of play.

## What makes Gothic Gothic (standard)

Original (load screens, map, interface) and brand brief:

- **colony** — valley under **Barrier**: transparent dome over the entire valley, it runs blue-purple lightning.
  The most recognizable image of the first part, in the second - the Valley of the Mines behind the same pass.
- **Brutality**: palisades of logs, shacks, fires, rags, leather, rusty iron; earth, dirt, moss.
- **Light**: warm torches and fires against a cold blue night; magic and **ore** glow in cold blue.
- **People**: miners, guards in homemade armor, novices, magicians in robes; faces tired, winded.
- **Paper**: the hero's diary, letters with seals, a map on parchment with torn edges - the interface of the game.

Traps to Avoid (brand brief and fan sites practice): skulls, swords, dragons and metal
fan-fashion; "AI image" (brains, glow of circuits); copy of official artwork logos and fonts.
We do not draw exact models of official characters: only images of people in the colony.

## Action

Your pictures through `image_gen`, the prompts write Claude, selects and processes, too Claude. One style for everything:
oil painting with cinematic light, light shade like Rembrandt, earthy palette, warm fire against
cold blue-night.

| Picture | Where on the page | Format |
|---|---|---|
| Valley under the Barrier at night | background of the first screen, left darkened under the title | 16:9, flat-left |
| The old magician in the dark robe | the conversation is near (Xardas is the conversationalist) | 3:4, dark-face |
| The miner, the guard, the novice, the hunter | the people "of the colony" strip before "What already works" | 3:4, black-sided |
| Parchment | "How the conversation goes" - a diary page with torn edges | square, flat paper without edges |

The ragged edges of parchment are made by a SVG mask, not a picture: so the edge does not depend on the size of the block.

Images go to the site in WebP (background to ~250 KB, portraits to ~80 KB): the repository stores everything forever.
The source in full size and the prompts lie outside git, in `~/.local/share/gothic-ai/site-art/`.

## Acceptance

- The image is taken by the user’s eye in the entire page, on 1440 and 390 px, rather than separately.
- Limiters: the title on top of the background is read (contrast of text to darkened background is not lower than 7:1). Not one at all
  the picture has no letters, logos and watermarks. There is no horizontal scrolling on the phone, but the first screen
  it weighs no more than the previous one plus ~300 KB.
- If the second round of edits of one picture is not accepted, the third selection does not begin: first analysis of the cause.

## Outcome (2026-11-04)

First round of `image_gen`: eight images, `~/.local/share/gothic-ai/site-art/prompts/` prompts, source codes
`raw/` there. All received Claude from the first round; user's eye - from the page pictures.

- **Valley under the Barrier**, two-way. `hero-b` — on the first screen (`valley.webp`): the sky on the left is calm,
  camp arch-fortress. `hero-a` with a mine coprom on the slope - at the top of the inner pages and in the basement
  (`valley-2.webp`).
- **Magician, miner, guard, novice, hunter** — 768×1024, 30–55 KB. The magician stands next to the "phrase Remarks
  No one wrote Xardas". The other four are a stripe of "People of the Colony," signed as illustrations.
- **Parchment** came out too yellow. Saturation reduced by half, the average color #C1A872.

The layout changed to the pictures: the first screen is a valley on the whole screen, like a game screensaver. The roller went to
the conversation: the take and its decoding now stand next to each other. Darkening is left only under the text to the dome
The barrier was read across the sky. The valley is a separate picture on the phone, the headline starts where the image is
she's going into the dark.
