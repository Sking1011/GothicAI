---
name: compose-music
description: Compose, arrange or revise original GothicAI music for locations, day and night, encounters and reusable musical cues. Use for soundtrack analysis that leads to new material, MIDI, rendered performances and adaptive music transitions.
---

# Compose music for GothicAI

Start in the [composition workspace](../../../scripts/content/music/README.md). Follow the requested scope. A sketch can stand alone. For a regional set, look up the cue IDs, neighbours and unresolved locations in the local soundtrack atlas when available. Keep dialogue, localization and effects unchanged in a music task.

## Find the musical idea

- Use Gothic II as the sole stylistic reference for all new and revised cues, including menus, open landscapes, battles and story scenes. Keep one musical language from the first note through the climax and loop. Reserve Gothic III for separate pieces if the user later requests them.
- When given a reference, work from available audio or a score. Identify the pulse, metre, tonal centre, bass movement, motif contour, phrase lengths, entries and silences. Tie observations to bars or timestamps. Mark uncertain pitches in a mixed recording. If the source is missing, distinguish a stylistic proposal from a transcription.
- Choose a Gothic II cue with a similar role. Vary register, rhythm and space to fit the place. For example, a mine can hold a low pedal under short bow strokes. A pass can open up with a distant flute answer and a longer rest. Write a new melody and accompaniment. Keep game samples, transcriptions and recordings out of the production bank.
- Prioritize musical memory. Curate roughly 100 active recordings across all worlds. Choose an unmistakable day and night pair for a broad area. Bring it back on return. Let houses, shops, camps and short caves inherit the surrounding music. A sustained change of setting can earn its own pair. Reuse shared pieces for comparable situations. Keep alternate takes in the archive.
- Compare the opening motif, its development, the loop and the return from danger with the strongest existing candidate. Keep a cue playing across boundaries that select the same ID. Listen to a short visit and a return before adding a change. Leave room for ambience. A change of register, harmony and phrasing can connect day and night without repeating the arrangement.
- Keep exploration spacious. Let a regional threat cue hint at the local motif, then let combat develop its rhythm. A location name identifies a place. It says nothing about who is there or what has happened.
- Keep [music independent of the plot](../../../scripts/content/music/README.md#music-and-situations). Describe a shared cue by its musical role, mood, intensity, duration and ending. Give it a stable ID and list possible uses separately. Try it in two different situations. Never require a particular quest, character, chapter, faction, item, outcome or order of events to write or select the music. Avoid signalling a twist before the player can perceive it.

## Write and listen

1. Write editable parts in the workspace. Use [K1](../../../scripts/content/music/k1.py) for notation examples and the [ensemble](../../../scripts/content/music/ensemble.py) for supported loops. Choose the form, register, articulation and tempo changes for the new music. For one-shots preserve the natural ending and omit loop metadata.
2. Render a fresh take with independent instruments. Check MIDI note endings against the bar grid and listen to the exposed lead and full mix. Compare the opening, busiest passage and ending with the Gothic II reference at matched loudness. Check dynamics against neighbouring themes. Record the sources, versions and any instrumentation still missing.
3. For a loop, listen across the actual end and restart, including the reverb tail. Mark exits where the leading voice can finish. Audition each transition against the next entrance. A technically accurate fade can still arrive late. In the K1 pilot a two-bar exit kept the old theme for 7.6 seconds after entering the farm.
4. Archive each finished stereo master as lossless FLAC. Encode the game copy directly from that master as Ogg Opus (`.opus`), 48 kHz stereo, 128 kbps VBR. Follow the [music format checks](../../../scripts/content/music/README.md#music-formats) before switching an installed cue.
5. Give the user a playable local recording, the score or MIDI and a concise listening note. Distinguish a rendered preview, a staged candidate and sound recorded in the game. If only MIDI is available, state what is missing for the intended sound.

For integration follow the [overlay and listening checks](../../../scripts/content/music/README.md#game-checks). Use [asset-manifest](../asset-manifest/SKILL.md) for delivery or acceptance. A request to compose or audition music leaves the working installation unchanged.
