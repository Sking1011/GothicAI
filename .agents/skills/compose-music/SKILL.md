---
name: compose-music
description: Compose, arrange or revise original GothicAI music for locations, day and night, encounters and story scenes. Use for soundtrack analysis that leads to new material, MIDI, rendered performances and adaptive music transitions.
---

# Compose music for GothicAI

Start in the [composition workspace](../../../scripts/content/music/README.md). Follow the requested scope. A sketch can stand alone. For a regional set, look up the cue IDs, neighbours and unresolved locations in the local soundtrack atlas when available. Keep dialogue, localization and effects unchanged in a music task.

## Find the musical idea

- When given a reference, work from available audio or a score. Identify the pulse, metre, tonal centre, bass movement, motif contour, phrase lengths, entries and silences. Tie observations to bars or timestamps. Mark uncertain pitches in a mixed recording. If the source is missing, distinguish a stylistic proposal from a transcription.
- Choose the scale of the ensemble by place. A confined mine might use the sparse, rough low strings and exposed intervals of Gothic I–II. A broad vista might call for Gothic III's sustained strings, answering woodwinds and distant horns. Write a new melody and accompaniment. Keep game samples, transcriptions and recordings out of the production bank.
- Give each recognizable place distinct daytime and nighttime music. Link them with a short interval or cadence, then change the phrasing, register, harmony and space between entries. For instance, the K1 farm moves from oboe over plucked 6/8 to a viola line over guitar in 4/4. Avoid turning every village into another K1.
- Keep exploration spacious. Let a regional threat cue hint at the local motif, then let combat develop its rhythm. Check whether a special encounter or a one-shot scene has its own assignment before reusing a regional loop.

## Write and listen

1. Write editable parts in the workspace. Use [K1](../../../scripts/content/music/k1.py) for notation examples and the [ensemble](../../../scripts/content/music/ensemble.py) for supported loops. Choose the form, register, articulation and tempo changes for the new music. For one-shots preserve the natural ending and omit loop metadata.
2. Render a fresh take with independent instruments. Check MIDI note endings against the bar grid, listen to the exposed lead and the full mix, and compare dynamics with neighbouring themes at matched playback volume. Record the sources, versions and any instrumentation still missing.
3. For a loop, listen across the actual end and restart, including the reverb tail. Mark exits where the leading voice can finish. Audition each transition against the next entrance. A technically accurate fade can still arrive late. In the K1 pilot a two-bar exit kept the old theme for 7.6 seconds after entering the farm.
4. Give the user a playable local recording, the score or MIDI and a concise listening note. Distinguish a rendered preview, a staged candidate and sound recorded in the game. If only MIDI is available, state what is missing for the intended sound.

For integration follow the [overlay and listening checks](../../../scripts/content/music/README.md#game-checks). Use [asset-manifest](../asset-manifest/SKILL.md) for delivery or acceptance. A request to compose or audition music leaves the working installation unchanged.
