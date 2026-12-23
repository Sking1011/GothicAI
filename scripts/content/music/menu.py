# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "mido==1.3.3", "numpy==2.5.5", "pyloudnorm==0.2.0",
#     "scipy==1.18.1", "soundfile==0.14.0",
# ]
# ///
"""S02, Under the Sky of Myrtana. A continuous 64-bar menu loop after S01."""

import argparse
import json
from collections import defaultdict
from pathlib import Path

import ensemble as k1
import mido
import numpy as np
import pyloudnorm as lu
import soundfile as sf
import start_ensemble as s01
from scipy import signal

RATE = s01.rate
TPQ = s01.ticks
MARKS = {
    1: "A thread of silver",
    9: "Under the hill",
    17: "The call",
    25: "Over the water",
    33: "The far bank",
    41: "Under the sky",
    49: "Sun through the trees",
    57: "Before the dawn",
}
# The first sixteen bars span one original menu cycle. Breathe at phrase ends.
SECONDS = np.array(
    [2.724] * 16
    + [
        2.69,
        2.64,
        2.63,
        2.69,
        2.64,
        2.61,
        2.63,
        2.78,
        2.65,
        2.61,
        2.59,
        2.69,
        2.65,
        2.61,
        2.62,
        2.696,
    ]
    + [2.55, 2.54, 2.53, 2.54, 2.49, 2.44, 2.43, 2.58, 2.48, 2.44, 2.46, 2.5, 2.47, 2.45, 2.5, 2.60]
    + [
        2.68,
        2.67,
        2.72,
        2.82,
        2.79,
        2.80,
        2.83,
        2.93,
        2.92,
        2.89,
        2.87,
        2.95,
        2.97,
        3.04,
        3.18,
        2.94,
    ]
)
for i, seconds in enumerate([43.584, 42.416, 40, 46]):
    section = SECONDS[i * 16 : i * 16 + 16]
    section *= seconds / section.sum()
BARS = np.r_[0, np.cumsum(SECONDS)]
CHORDS = [
    "D5",
    "Dsus4",
    "Gm(add9)",
    "D5",
    "G5",
    "Eb",
    "Cm",
    "Dsus4",
    "G5",
    "Gm",
    "Gm(b6)",
    "Gm9",
    "Cm/G",
    "Gm/D",
    "Ebmaj7",
    "D7",
    "Gm9",
    "Bb/F",
    "Ebmaj7",
    "F",
    "Cm9",
    "Gm/Bb",
    "Am7b5",
    "D",
    "Gm",
    "Bb",
    "C",
    "Dm",
    "Ebmaj7",
    "Cm",
    "D7sus4",
    "D",
    "Ebmaj7",
    "Bb/D",
    "Cm9",
    "Gm/Bb",
    "Am7b5",
    "Bb",
    "Cm6",
    "D7",
    "Gm9",
    "Bb/F",
    "Ebmaj7",
    "Bb/D",
    "Cm9",
    "Eb/Bb",
    "D7sus4",
    "D",
    "Gm",
    "C/G",
    "Cm/G",
    "Gm/D",
    "Ebmaj7",
    "Bb",
    "Cm9",
    "Dm",
    "Gm",
    "F/A",
    "Bb",
    "Eb/G",
    "Cm",
    "Gm/D",
    "Dsus4",
    "D5",
]
# Open strings below, a fingerboard shape above. Fingerings are in sounding pitch.
VOICINGS = {
    "g": "G2 D3 G3 Bb3 D4 A4",
    "b": "Bb2 F3 Bb3 D4 F4 C5",
    "e": "Eb2 Bb2 G3 Bb3 D4 G4",
    "f": "F2 C3 A3 C4 F4 A4",
    "c": "C3 G3 C4 Eb4 G4 D5",
    "m": "D3 A3 D4 F4 A4 C5",
    "a": "A2 Eb3 G3 C4 Eb4 G4",
    "s": "D3 A3 C4 D4 G4 A4",
    "d": "D3 A3 C4 D4 F#4 A4",
    "u": "C3 G3 C4 E4 G4 D5",
    "q": "G2 D3 G3 A3 D4 G4",
    "x": "D3 A3 D4 G4 A4 D5",
}


def score():
    tracks = defaultdict(list)

    def put(part, bar, beat, pitch, length, velocity):
        start = (bar - 1) * 4 + beat
        if not (0 <= start < start + length <= 256 and 0 < velocity < 128):
            raise ValueError((part, bar, beat, pitch, length, velocity))
        for p in pitch.split("/"):
            tracks[part].append((start, k1.key(p), length, velocity))

    def line(part, first, v, music):
        # Quarter notes, optional dynamic inflection. All rests count.
        for b, row in enumerate(music.split("|"), first):
            t = 0.0
            for cell in row.split():
                name, beats, *dv = cell.split(":")
                d = float(beats)
                if name != "_":
                    put(part, b, t, name, d * 0.97, v + (int(dv[0]) if dv else 0))
                t += d
            if abs(t - 4) > 1e-6:
                raise ValueError((part, b, row, t))

    def strike(part, bar, beat, v, d=1.6):
        put(part, bar, beat, "C3", d, v)

    def ripple(part, bar, t, notes, v, step=0.075):
        for i, p in enumerate(notes.split()):
            put(part, bar, t + step * i, p, 2.4 - step * i, v - 2 * i)

    def pick(part, first, shapes, v, patterns):
        for j, shape in enumerate(shapes):
            if shape == "-":
                continue
            notes = VOICINGS[shape].split()
            # A dot leaves the picking hand still for one eighth.
            pattern = patterns[j % len(patterns)]
            for i, finger in enumerate(pattern):
                if finger == ".":
                    continue
                dv = [3, -9, -4, -2, 0, -7, -4, -8][i]
                put(part, first + j, i / 2, notes[int(finger)], 1.9 if i < 4 else 1.21, v + dv)

    # I. Answer the harp in First Glint. A single line passes to the guitar.
    line("harp", 1, 38, "D4:2.5 _:0.5 A3:1:-5 | G3:2 D4:1.75:-3 _:0.25")
    line("guitar", 3, 42, "Bb3:1.5 A3:0.5:-5 G3:2 | A3:1.5 _:0.5 D3:2:-6")
    put("bow", 4, 0.62, "D3", 3.08, 32)
    line("bow", 5, 40, "G2:4 | Bb2:4:-3 | C3:3 G2:1 | A2:4:-3")
    line("guitar", 5, 46, "D4:3 _:1 | Bb3:1.5 A3:0.5 G3:2:-5 | _:2 Eb3:1 C4:1 | G3:1.5 _:2.5")
    put("harp", 6, 0.1, "Eb3", 3.1, 38)
    put("harp", 8, 0.1, "D3/A3", 3.2, 39)
    put("bass", 8, 0.35, "D2", 3.46, 36)
    strike("hide", 5, 0.06, 39)
    strike("hand", 6, 3.51, 33, 0.5)

    # Low pedal, an answer a semitone below and dry skin against ringing strings.
    put("bass", 9, 0, "G1", 15.62, 47)
    put("bass", 13, 0, "G2", 3.84, 48)
    put("bass", 14, 0, "D2", 3.82, 46)
    put("bow", 9, 0, "D3", 7.9, 44)
    line("viola", 9, 47, "_:2 D4:2 | Bb3:2.5 A3:1.5:-5 | Eb4:4:5 | D4:3.5 _:0.5")
    line("bow", 11, 47, "G2:4 | D3:4 | Eb3:4:4 | D3:4 | Bb2:4 | A2:4")
    line("bass", 15, 54, "Eb2:4 | D2:3 _:1")
    line(
        "pipe",
        13,
        47,
        "_:0.5 G4:2 Eb4:1.5:-3 | D4:2.5 _:1.5 | _:2 Bb4:1 A4:1:-6 | G4:1 F#4:1.5 _:1.5",
    )
    pick("guitar", 9, "q-gqcg", 46, ["0..14..3", "1.3.4...", "0.213.4."])
    ripple("harp", 15, 0, "Eb2 Bb2 G3 D4", 53)
    put("harp", 16, 0, "D3", 3, 47)
    put("harp", 16, 1.52, "C4", 1.65, 41)
    for b, v in [(9, 59), (11, 50), (13, 55), (15, 45)]:
        strike("hide", b, 0, v)
        strike("hand", b, 0.54, v - 10, 0.72)
        strike("hand", b + 1, 2.52, v - 16, 0.6)
    strike("iron", 9, 0.09, 34, 3.5)
    strike("air", 16, 2.28, 35, 1.7)

    # II. Horn pickup, wide sixth, two falling steps, then the open fifth.
    put("horn", 16, 3.01, "D3", 0.96, 59)
    put("horn", 17, 3.5, "D4", 2.2, 70)
    line(
        "horn",
        17,
        69,
        "Bb3:1.5:5 A3:0.5:-4 G3:1.5 _:0.5 | _:1.75 C4:0.75:-4 Bb3:1.5 | "
        "A3:0.5:-6 G3:2:1 Bb3:1.5:-5 | C4:2.5 A3:0.75:-7 _:0.75 | "
        "G3:1.5 Eb3:0.5 F3:1 G3:1 | Bb3:2.5 D3:1:-6 _:0.5 | "
        "Eb3:2 G3:1 C4:1:-3 | A3:1 F#3:1.75:-6 _:1.25",
    )
    line("bass", 17, 53, "G1:4 | F2:4 | Eb2:4 | F2:4 | C2:4 | Bb1:4 | A1:4 | D2:3 _:1")
    line(
        "viola",
        17,
        44,
        "D4:3.75 _:0.25 | F4:2 D4:2 | Eb4:3.5 _:0.5 | C4:2.5 F4:1.5:-4 | "
        "Eb4:2.5 D4:1.5 | D4:4 | C4:2 Eb4:2 | D4:3 _:1",
    )
    pick("guitar", 17, "gbefcga-", 49, ["0.12.321", "0.213.2.", "0.1.23.1", "0.13..2."])
    pick("harp", 17, "--e--g-d", 45, ["1...4..3", "..2.3.4.", "02.34...", "01.3.4.."])
    put("bow", 21, 0.4, "C3", 3.3, 46)
    put("bow", 22, 0, "G2", 5.61, 43)
    put("bow", 24, 0, "D3", 3.21, 54)
    put("pipe", 20, 2.64, "F5", 0.66, 39)
    put("pipe", 20, 3.36, "D5", 1.1, 39)
    put("pipe", 24, 3, "D4", 0.96, 54)
    line(
        "pipe",
        25,
        59,
        "Bb4:1.5:4 A4:0.5:-4 G4:1.5 D5:0.5 | C5:1 Bb4:1.5 A4:0.5:-6 Bb4:1 | "
        "C5:0.75:2 D5:0.25:-4 E5:2 G4:1:-4 | A4:2.25 F4:1:-7 _:0.75 | "
        "_:0.5 G4:0.5 Bb4:1 D5:1.5 C5:0.5 | Bb4:1 G4:0.5 Eb4:0.5 G4:1.5 _:0.5 | "
        "A4:1.5 G4:0.5 Eb4:1.5 D4:0.5 | F#4:2:-4 _:2",
    )
    line("bass", 25, 52, "G1:4 | Bb1:4 | C2:4 | D2:4 | Eb2:4 | C2:4 | D2:4 | D2:2.5 _:1.5")
    line(
        "bow",
        25,
        47,
        "D3:4 | Bb2:3 F3:1 | E3:2 C3:2 | A2:2 D3:2 | G2:4 | Eb3:4 | A2:3 C3:1 | D3:3 _:1",
    )
    line("vlnf", 27, 38, "G4:4 | F4:3.25 _:0.75 | Bb4:4:4 | G4:3 _:1 | C5:3.5 _:0.5 | A4:2.5 _:1.5")
    pick("guitar", 25, "gbumecsd", 47, ["0.12.321", "012.3.21", "0.21..32", "1.3.2..."])
    pick("harp", 25, "g-u-e-s-", 48, ["0..34..2", "0.......", "0.13..4.", "0......."])
    put("horn", 29, 0.05, "G3", 2.62, 47)
    put("horn", 30, 0.09, "C3", 3.05, 44)
    for b in [17, 21, 25, 29]:
        strike("hide", b, 0.06, 53)
        strike("hand", b + 1, 1.5, 37, 0.55)
        strike("hide", b + 2, 0.03, 43, 1.03)
        strike("hand", b + 2, 3.51, 42, 0.62)
    put("kettles", 32, 0.08, "D2", 1.8, 48)

    # III. The expected G minor cadence opens onto E-flat major.
    line(
        "viola",
        33,
        60,
        "G3:1.5 Bb3:1 D4:1.5 | F4:2.5 D4:1.5:-3 | Eb4:1.5 D4:0.5 C4:1 G3:1 | "
        "Bb3:2.75 _:1.25 | C4:1.5 Eb4:0.5 G4:2 | F4:1.5 D4:1 Bb3:1.5 | "
        "C4:2.5 Eb4:1.5 | D4:2 C4:1 A3:1",
    )
    line(
        "bow",
        33,
        53,
        "Bb2:4 | F3:4 | G2:4 | D3:4 | Eb3:4 | F3:3 D3:1 | Eb3:2 C3:2 | A2:2 F#3:1.5 _:0.5",
    )
    line("bass", 33, 56, "Eb2:4 | D2:4 | C2:4 | Bb1:4 | A1:4 | Bb1:4 | C2:4 | D2:3 _:1")
    line("horn", 33, 50, "Eb3:3 _:1 | D3:3 _:1 | C3:4 | G3:2 D3:1 _:1")
    line("vlnf", 33, 43, "Bb4:4 | A4:2 Bb4:2 | G4:2.5 Eb4:1.5 | D4:3 _:1")
    pick("harp", 33, "ebcgabcs", 54, ["01.23.4.", "12.4.3.2", "0.13.4.3", "0.2.34.."])
    line("choir", 35, 38, "G3:4 | Bb3:4 | C4:3 G3:1 | Bb3:3 F3:1 | G3:2 A3:2 | A3:3.5 _:0.5")
    line("vlnf", 37, 52, "Eb4:1 G4:1 C5:2 | D5:3.5 _:0.5 | Eb5:2 D5:1 C5:1 | A4:2 F#4:1.25 _:0.75")
    line("horn", 37, 63, "A3:3 C4:1 | D4:2 F3:2 | G3:2.5 C4:1.5 | A3:1.9 _:1.1 D3:1:5")
    pick("pizz", 37, "abcs", 53, ["1..2..1.", "12..3.2.", "1.23..1.", "1.3.1..."])
    for b, k in [(33, "Eb2"), (37, "A2"), (39, "C3")]:
        put("kettles", b, 0, k, 1.52, 58)
    for t, v in [(0, 61), (1.5, 61), (2, 65), (2.5, 71), (3, 76)]:
        put("kettles", 40, t, "D2", 0.47, v)
    strike("air", 40, 1.82, 51, 2.21)
    strike("breath", 40, 2.05, 53, 1.74)
    strike("drum", 41, 0, 99, 3.55)
    strike("crash", 41, 0.08, 64, 4)
    strike("gong", 41, 0.025, 51, 6)
    line(
        "horn",
        41,
        79,
        "Bb3:1.5:4 A3:0.5:-4 G3:1.5 D4:0.5 | F4:1.5 D4:1 C4:0.5 Bb3:1 | "
        "G3:2.5 Bb3:1.5 | D4:3.5 _:0.5 | C4:1.5 G3:0.5 Bb3:2 | "
        "Eb4:2 D4:1.5 Bb3:0.5 | A3:1.5 C4:0.5 D4:2 | F#3:2.5 A3:1 _:0.5",
    )
    line(
        "vlnf",
        41,
        65,
        "D5:3.5 _:0.5 | Bb4:2 C5:1 D5:1 | Eb5:1.5 D5:0.5 Bb4:2 | F5:3 D5:1 | "
        "Eb5:3 G5:1:3 | F5:0.5 Eb5:1.5 D5:2 | C5:1 Bb4:1 A4:1.5 G4:0.5 | A4:2 F#4:1.5 _:0.5",
    )
    line(
        "viola",
        41,
        60,
        "G4:2 D4:2 | F4:3 Bb3:1 | D4:2 Eb4:2 | F4:2 D4:2 | "
        "C4:2 Eb4:2 | G4:2 F4:2 | Eb4:2 C4:2 | D4:2 A3:1 _:1",
    )
    line(
        "choir",
        41,
        52,
        "G3/D4:4 | Bb3:4 | G3/Bb3:4 | D4:2.5 _:1.5 | G3/Eb4:4 | Bb3:4 | D4:2 C4:2 | A3:3.5 _:0.5",
    )
    line("bass", 41, 64, "G1:4 | F2:4 | Eb2:4 | D2:4 | C2:4 | Bb1:4 | D2:4 | D2:2.75 _:1.25")
    line(
        "bow",
        41,
        57,
        "G2:2 D3:2 | Bb2:2 F3:2 | Eb3:2 Bb2:2 | F3:2 D3:2 | C3:2 G2:2 | Eb3:2 G3:2 | A2:2 G2:2 | A2:1.5 F#2:1.5 _:1",
    )
    pick("harp", 41, "gbebcesd", 58, ["01.23.43", "12.3.412", "01.2.34.", "01.23..."])
    for b in range(37, 48):
        strike("hide", b, 0, 53 + (b >= 41) * 9)
        strike("hand", b, 1.48, 47, 0.56)
        if b % 2:
            strike("hide", b, 2.5, 45, 0.93)
            strike("hand", b, 3.49, 39, 0.54)
        else:
            strike("sand", b, 2, 39, 0.68)
            strike("sand", b, 2.5, 33, 0.5)
    for b, p in ((41, "G2"), (43, "Eb2"), (45, "C3"), (47, "D2"), (48, "D2")):
        put("kettles", b, 0, p, 1.63, 74)
    put("kettles", 48, 1.55, "A2", 0.57, 57)
    put("kettles", 48, 2.25, "D2", 0.7, 68)

    # IV. A brief Dorian light on the fourth, answered in the parallel minor.
    strike("drum", 49, 0, 83, 3.8)
    strike("iron", 49, 0.1, 41, 3.5)
    line(
        "bass",
        49,
        57,
        "G1:4 | G1:4 | G1:4:-4 | D2:4:-3 | Eb2:4:-4 | Bb1:4:-5 | C2:4:-6 | D2:3:-7 _:1",
    )
    line(
        "bow",
        49,
        55,
        "D3:4 | C3:4 | C3:4:-4 | Bb2:2 G2:2 | Bb2:4:-4 | F3:3:-6 _:1 | G2:4:-7 | A2:3:-7 _:1",
    )
    line("viola", 49, 56, "Bb3:2 D4:2 | E4:4 | Eb4:3.5 _:0.5 | D4:4:-5")
    line("vlnf", 49, 61, "G5:2.5 D5:1.5:-5 | C5:3.5 _:0.5 | G4:2 C5:2:-7 | Bb4:3:-12 _:1")
    line("horn", 49, 65, "G3/D4:3.5 _:0.5 | G3/C4:3.75:-6 _:0.25 | G3:4:-10 | D3:2:-13 _:2")
    line("choir", 49, 52, "G3/Bb3:4 | G3/E4:4:-6 | Eb4:3.8:-8 _:0.2 | D4:3:-13 _:1")
    ripple("harp", 49, 0.12, "G2 D3 G3 Bb3 D4", 59)
    for b in (50, 51):
        put("harp", b, 0.23, "C3", 3.05, 44)
        put("harp", b, 2.44, "G3", 1.75, 38)
    line(
        "pipe",
        52,
        50,
        "_:2 D5:1 C5:1:-3 | Bb4:1.5 G4:0.5 D5:2 | C5:1 Bb4:1 A4:1.5 _:0.5 | G4:2 Eb4:1.5 _:0.5 | D4:2.5:-6 _:1.5",
    )
    pick("guitar", 53, "ebcmgfb-", 45, ["0.12..3.", "012.3..1", "1.2.3.2.", "0...1..."])
    line("viola", 53, 44, "G3:4 | Bb3:4 | C4:2.5 Bb3:1.5 | A3:3 _:1")
    put("horn", 56, 3.07, "D3", 0.86, 45)
    line(
        "horn",
        57,
        48,
        "Bb3:1.5 A3:0.5 G3:2 | A3:2 C4:1.5:-5 _:0.5 | D4:2.5:-4 Bb3:1.5:-8 | G3:2:-9 _:2",
    )
    line("bass", 57, 43, "G1:4 | A1:4 | Bb1:4 | G1:4:-3 | C2:4:-3 | D2:4:-4 | D2:4:-9 | _:4")
    line(
        "bow",
        57,
        42,
        "D3:4 | C3:4 | F3:3 _:1 | Eb3:4:-2 | C3:2.5 G2:1.5 | D3:4:-5 | A2:3:-8 _:1 | _:4",
    )
    strike("hide", 57, 0, 43)
    strike("hand", 58, 1.45, 37, 0.63)
    strike("hide", 61, 0, 36)
    ripple("harp", 60, 0.15, "Eb3 G3 Bb3 D4", 42)
    line("guitar", 61, 41, "G3:1.5 Eb4:1 C4:1.5 | D4:1.5 Bb3:1 G3:1.5 | _:2 A3:2:-5 | _:4")
    put("viola", 61, 0, "Eb4", 3.74, 35)
    put("viola", 62, 0, "D4", 5.67, 32)
    ripple("harp", 63, 0.05, "D3 G3 A3", 36, 0.26)
    put("harp", 64, 0.12, "D3", 1.7, 32)
    return tracks


def render(k1_bank, intro_bank, out):
    k1.load_bank(k1_bank)
    bank = s01.bank_index(intro_bank)
    tracks = score()
    out.mkdir()
    rng = np.random.default_rng(20261220)
    length = round(BARS[-1] * RATE)
    bus = np.zeros((length, 2), dtype="float32")
    wet = np.zeros(length, dtype="float32")
    mid = mido.MidiFile(ticks_per_beat=TPQ)
    conductor = mid.add_track(name="Under the Sky of Myrtana")
    conductor.append(mido.MetaMessage("time_signature", numerator=4, denominator=4))
    for b, seconds in enumerate(SECONDS, 1):
        conductor.append(
            mido.MetaMessage(
                "set_tempo", tempo=round(seconds * 250000), time=4 * TPQ if b > 1 else 0
            )
        )
        if b in MARKS:
            conductor.append(mido.MetaMessage("marker", text=MARKS[b]))
    conductor.append(mido.MetaMessage("end_of_track", time=4 * TPQ))
    channels = [*s01.pitched, "pipe", None, "guitar", "pizz"]

    def at(beat):
        return np.interp(beat / 4, np.arange(len(BARS)), BARS)

    for part, events in tracks.items():
        channel = channels.index(part) if part in channels else 9
        from_k1 = part in ("pipe", "guitar", "pizz")
        if from_k1:
            program, pan, send = k1.cfg[part][:3]
        else:
            program, _, pan, send = s01.parts[part][:4]
        track = mid.add_track(name=part)
        if channel != 9:
            track.append(mido.Message("program_change", channel=channel, program=program))
            track.append(
                mido.Message(
                    "control_change", channel=channel, control=10, value=round(64 + 63 * pan)
                )
            )
        messages = []
        last = {}
        for j, (beat, pitch, d, v) in enumerate(sorted(events)):
            note = pitch if channel != 9 else program
            tick = round(beat * TPQ)
            if note in last:
                last[note][0] = min(last[note][0], tick)
            last[note] = [round((beat + d) * TPQ), note, 0]
            messages.extend([[tick, note, v], last[note]])
            t = max(0.0, at(beat) + rng.normal(0.0, 0.008 if channel == 9 else 0.011))
            duration = at(beat + d) - t
            if from_k1:
                raw = k1.draw(part, pitch, duration, v, rng, j)
                angle = (1 + pan) * np.pi / 4
                x = raw[:, None] * np.array([np.cos(angle), np.sin(angle)])
            else:
                x, send = s01.voice(part, pitch, v, duration, rng, j, bank)
            offset = round(t * RATE)
            k1.add(bus, offset, x)
            k1.add(wet, offset, x.mean(axis=1) * send)
        prev = 0
        for tick, note, v in sorted(messages):
            track.append(
                mido.Message(
                    "note_on" if v else "note_off",
                    channel=channel,
                    note=note,
                    velocity=v,
                    time=tick - prev,
                )
            )
            prev = tick
        track.append(mido.MetaMessage("end_of_track", time=256 * TPQ - prev))
    mid.save(out / "S02.mid")
    # Fold all early reflections and the hall decay into the same period.
    for side in range(2):
        hall = signal.oaconvolve(wet, s01.room(501 + side, 3.8))
        k1.add(bus[:, side], 0, 0.94 * hall)
    bus = s01.filter_audio(np.concatenate([bus[-RATE:], bus]), 26, "highpass")[RATE:]
    meter = lu.Meter(RATE)
    bus *= s01.amp(-20.3 - meter.integrated_loudness(bus))
    bus = np.tanh(bus * 0.81) / 0.81
    peak = max(abs(signal.resample_poly(x, 4, 1, axis=0)).max() for x in np.array_split(bus, 32))
    bus *= min(1.0, 0.86 / peak)
    if not np.isfinite(bus).all():
        raise ValueError("Non-finite menu audio")
    sf.write(out / "S02.wav", bus, RATE, subtype="PCM_16")
    data = {"bars": BARS.tolist(), "sections": MARKS, "chords": CHORDS, "parts": tracks}
    (out / "S02.json").write_text(json.dumps(data, indent=1) + "\n")
    print(
        "S02",
        sum(map(len, tracks.values())),
        "notes,",
        round(mid.length, 4),
        "s,",
        round(meter.integrated_loudness(bus), 2),
        "LUFS",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("k1_bank", type=Path)
    parser.add_argument("intro_bank", type=Path)
    parser.add_argument("out", type=Path, help="New take directory")
    args = parser.parse_args()
    render(args.k1_bank, args.intro_bank, args.out)
