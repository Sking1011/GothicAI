# Original music

Use [compose-music](../../../.agents/skills/compose-music/SKILL.md) to turn a location or encounter into an editable score and a listening copy. This directory holds the source of the music. Keep recordings, rendered MIDI, sample libraries and game data outside Git.

## How it works now

The paths below are relative to `~/.local/share/gothic-ai/` on the Mac.

| Purpose | Location | Contents |
|---|---|---|
| Current plan and reference material | `music/astra-2026-12-20/` | Local `soundtrack-plan.md`, `soundtrack-atlas.html`, listening notes and the K1 pilot |
| Work on a take | `music/compositions/<set>-<version>/` | MIDI, timing sheets, individual draft WAVs and listening notes |
| Game candidate | `content-staging/music-<set>-<version>/` | Audio in `music/` and area assignments in `music.d/<set>.json` when needed |
| Working game after approval | `content/` | The approved files at the same relative paths, with ownership and version in the [manifest](../../../data/content/manifest.json) |

### Play or rebuild K1

Run from the repository root. Each command creates a new take. Choose a fresh name when repeating a command. The first command works without a sample bank or game installation.

```sh
uv run --python 3.12 scripts/content/music/k1.py notation

bank="$HOME/.local/share/gothic-ai/music/astra-2026-12-20/k1/sources"
uv run --python 3.12 scripts/content/music/k1.py barn K1.08N --bank "$bank"
uv run --python 3.12 scripts/content/music/k1.py rehearsal --bank "$bank"
```

The second command renders the night theme at Lobart's farm in `music/compositions/k1-barn/`. The third renders the entire set, writes timing sheets alongside the MIDI, checks the [overlay schema](../../../sdk/v3/schemas/media/music.schema.json) and stages the game files in `content-staging/music-k1-rehearsal/`. Selecting individual cues always produces drafts. The renderer never installs an asset.

The [source list](instruments.tsv) gives each local WAV name, SHA-256 and origin. For a different machine, supply the verified bank or reconstruct it from the pinned VCSL and VSCO 2 CE URLs and the samples in the [FreePats Spanish Classical Guitar](https://freepats.zenvoid.org/Guitar/acoustic-guitar.html) SFZ archive dated 2019-06-18. The `night/` prefix denotes the pilot's local extraction directory. Use the first column as the destination filename. Preserve source and licence records alongside the bank. MIDI carries the parts and tempo changes. The WAV captures the actual timbres and room.

### Write a new cue

Keep related scores together in a Python file named for the set. Reuse [ensemble.py](ensemble.py) for looped parts. The [K1 score](k1.py) demonstrates plucked patterns, held strings, solo lines and combat ostinatos. Its harmony, exit points and map boxes belong to the tower road and farm.

```python
from ensemble import Score

cue = Score("K1.07D", "The First Road", 8, 14, "g u f c", {1: "Opening"})
cue.melody("pipe", 3, "_:5 D5:1 F5:1 A5:1:-6 | G5:2.5 E5:1.5 D5:2:-5 _:2", 53)
```

This excerpt illustrates the notation. Supply a distinct ID for a new piece. A score specifies the ID, MIDI title, eighths per bar (8 for 4/4 or 6 for 6/8), total seconds, one chord symbol per bar and section names keyed by bar number. The chord symbols guide accompaniment functions. They make no sound on their own.

- Use one-based bars and offsets in eighth notes. In `melody`, write `pitch:duration[:velocity_delta]`, separate bars with `|`, join simultaneous notes with `/`, use `_` for a rest and `-` for an empty bar. For precise attacks use `cue.note(part, bar, offset, pitch, duration, velocity)`.
- Pass an existing private directory to `cue.render(work)` for MIDI. For audio call `load_bank(bank)` from `ensemble` first and pass an existing WAV directory to `cue.render(work, wav_dir)`. Render a fresh score instance for each take. The cue ID seeds performance variation.
- The final ID letter selects the starting mix level. K1 uses D for day (−19.3 LUFS), N for night (−20.4), T for threat (−21.8) and F for fight (−18.5). Compare at the same playback volume. Check peaks, note endings, MIDI duration against the master and the end-to-start seam. This renderer wraps reverb tails and is specific to looping music.

### Render S01, First Glint

[The score](start.py) includes the 43.143-second composition and an independent 8-second arrangement. Both are one-shots. Their offsets and durations are in quarter notes. The [renderer](start_ensemble.py) synthesizes seven voices for each choir pitch and lets the room decay at the end. Use the existing bank below or supply the 34 horn, bow, bass, viola, harp, skin and tap WAVs from [K1](instruments.tsv) together with the 18 [additional samples](start-instruments.tsv) in one directory. The renderer verifies hashes and creates a fresh destination.

```sh
session="$HOME/.local/share/gothic-ai/music/compositions/start-v1"
uv run --python 3.12 scripts/content/music/start.py "$session/bank" "$session/rehearsal"
```

In the original session, open `index.html` to compare the two masters in `master/` with the local reference. Only the listening guide reads the original. The render is independent of the game.

The [first render](../../../OpenGothic/common/mainwindow.cpp) checks for `music/GAMESTART.WAV` when music is enabled. This one-shot needs no area assignment. The [music provider](../../../OpenGothic/common/gamemusic.cpp) lets the full tail finish before starting the latest requested theme from its first frame. Selecting New Game later in the same process does not replay the cue. Without a music override the engine uses the original global sound path.

## Game checks

Set `OPENGOTHIC_CONTENT` for the test process to the candidate directory containing both `music/` and `music.d/`. Omit that override to use the normal installation, which includes K1 and S01 on the project Mac. The [music loader](../../../OpenGothic/common/resources_media.cpp) resolves `file` relative to `music/`. Use the exact filename with extension. Preserve the imported base.

For each new area map both `DAY` and `NGT` to `STD`, `THR` and `FGT`. Check the six keys against the intended masters, the loop bounds against decoded audio and `phraseEndsMs` against the performed bar times. See [adaptive music](../../../docs/asset-migration.md#adaptive-music-p16) for area precedence and transition timing. A schema check alone cannot establish that the music is audible.

When testing in game, follow the [bench rules](../../../AGENTS.md#tests). Capture sound with `MUSIC=1 SOUND=1 TEMPEST_AUDIO_LOOPBACK=48000`. Compare the log with the recorded mix for short visits, sustained crossings, day and night, threat with a sheathed weapon, combat with a drawn weapon and the return to peace. Check resuming from a save. Note both the time spent waiting and the accuracy of the chosen transition.

Use [asset-manifest](../../../.agents/skills/asset-manifest/SKILL.md) for installation and acceptance. Keep the candidate isolated until installation is authorized. The game needs only the matching audio and overlay files.

## Plan and log

K1 v1.1 covers the tower descent and Lobart's farm. The candidate in `content-staging/music-k1-v1.1/` reproduces the pilot's six masters and overlay byte for byte. The six MIDI files in `music/compositions/k1-v1.1/` also match. Total duration is 634 seconds for 3,018 notes. The original pilot report in `music/astra-2026-12-20/k1/README.md` records 10 of 12 in-game combinations. Daytime combat and nighttime threat on the road remain open.

On 2026-12-20 the user requested installation of K1 v1.1. All six WAV files and `music.d/k1.json` were installed under the normal Mac content root and registered as `music-k1` with status `installed_under_review`. The stage remains available for comparison. [Installation record](../../../docs/content-delivery.md#log).

On 2026-12-20 the user selected the full S01 v1. The installed `music/GAMESTART.WAV` matches `music/compositions/start-v1/master/S01.wav` and the copy in `content-staging/music-s01-v1/`. The [manifest](../../../data/content/manifest.json) records `music-s01` as `installed_under_review`. The 8-second arrangement and the early crossfade in `master/into-road.wav` remain listening examples. To check the actual handoff, start recording on the first bench command, change areas and time during S01 and record past its end. Check both the mix and the log with `OPENGOTHIC_SOUND_LOG=1` to catch a second copy on the effects channel.
