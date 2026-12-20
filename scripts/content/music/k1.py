# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "mido==1.3.3", "numpy==2.5.5", "pyloudnorm==0.2.0",
#   "scipy==1.18.1", "soundfile==0.14.0", "jsonschema==4.26.0",
# ]
# ///
"""Concert-pitch parts for the southern road and Lobart's farm."""

import argparse
import json
import re
from pathlib import Path

import jsonschema
from ensemble import Score, key, load_bank

chords = {
    k: v.split()
    for k, v in {
        "g": "G2 D3 G3 Bb3 D4 G4",
        "u": "G2 D3 G3 A3 D4 A4",
        "b": "Bb2 F3 Bb3 D4 F4 Bb4",
        "f": "F2 C3 F3 A3 C4 F4",
        "c": "C3 G3 C4 E4 G4 C5",
        "x": "C3 G3 C4 Eb4 G4 C5",
        "d": "D3 A3 D4 F4 A4 D5",
        "e": "Eb2 Bb2 Eb3 G3 Bb3 Eb4",
        "r": "D3 A3 D4 G4 A4 D5",
        "v": "D3 A3 D4 F#4 A4 D5",
        "a": "A2 E3 A3 C4 E4 A4",
        "i": "Bb2 D3 G3 Bb3 D4 G4",
        "h": "D2 A2 D3 F3 A3 D4",
        "j": "G2 C3 G3 C4 E4 G4",
        "k": "F2 Bb2 F3 Bb3 D4 F4",
        "p": "G2 D3 G3 C4 Eb4 G4",
        "s": "G2 D3 G3 A3 C4 F4",
        "z": "D2 A2 D3 G3 C4 D4",
    }.items()
}


def pluck(s, k, lo, hi, patterns, v, span=1.0, sway=0.0):
    for m in range(lo, hi + 1):
        a = chords[s.form[m - 1]]
        pat = patterns.split()[(m - lo) % len(patterns.split())]
        u = s.b / len(pat)
        for j, pos in enumerate(pat):
            if pos == "-":
                continue
            i = int(pos)
            n = key(a[i])
            if k in ("guitar", "lute") and n < 38:
                n += 12
            at = j * u + 0.026 + (0.042 if j % 2 else 0) * sway
            leng = min(
                s.b - at - 0.021,
                u * (3.74 if i == 0 else 2.45 if i < 3 else 1.53) * span,
            )
            vel = (
                v
                + (5 if j == 0 else 0 if j == len(pat) // 2 else -7)
                + s.rng.integers(-4, 4)
                + [1, 3, 0, -4][(m - lo) % 4]
            )
            s.note(k, m, at, n, leng, vel)


def bass(s, lo, hi, v, inst="bow", kind=0):
    for m in range(lo, hi + 1):
        n1, n2 = map(key, chords[s.form[m - 1]][:2])
        parts = [
            [(0, n1, 0.93)],
            [(0, n1, 0.57), (0.60, n2, 0.29)],
            [(0, n1, 0.44), (0.5, n2, 0.35)],
            [(0, n1, 0.67)],
        ]
        for j, (at, n, d) in enumerate(
            parts[kind[(m - lo) % len(kind)] if isinstance(kind, list) else kind]
        ):
            s.note(
                inst,
                m,
                at * s.b,
                n,
                d * s.b,
                v + (-6 if j else 0) + [0, 2, 1, -3][(m - lo) % 4],
            )


def roll(s, k, m, ids, v, at=0.01):
    a = chords[s.form[m - 1]]
    for j, i in enumerate(ids):
        b = at + j * 0.079
        s.note(k, m, b, a[int(i)], s.b - b - 0.11, v - 2 * j)


def line(s, k, m, txt, v):
    for j, bar in enumerate(txt.split()):
        if bar == "-":
            continue
        ns = bar.split(",")
        unit = s.b / len(ns)
        for i, n in enumerate(ns):
            if n != "_":
                s.note(
                    k,
                    m + j,
                    i * unit + 0.026,
                    n,
                    unit - 0.119,
                    v + [0, 3, -2, -4][j % 4] - 2 * i,
                )


def road():
    s = Score(
        "K1.07D",
        "The First Road",
        8,
        142,
        "g u f c  g f c u  b f x r  g i c f  b e x r  e b f g  x g a r  g f c u  b x r g  e f u g",
        {
            1: "Beyond the tower",
            5: "Down to the pasture",
            13: "Small footsteps",
            21: "The land opens",
            29: "Return",
            37: "Stile",
        },
        2.97,
    )
    assert s.bars == 40
    p = s.melody
    pluck(s, "harp", 1, 4, "0-14-2-3 0-241-3- 01-4231- 0-12--3-", 61)
    line(s, "bow", 1, "- G2 F2 C3,G2", 48)
    p("pipe", 3, "_:5 D5:1 F5:1 A5:1:-6 | G5:2.5 E5:1.5 D5:2:-5 _:2", 53)
    hook = "D5:1 G5:2.5 A5:0.5 F5:1.5 E5:0.5 D5:1.5 _:0.5 | A4:1 C5:1 D5:1 F5:2 C5:2:-3 _:1 | E5:1.5 G5:0.5 A5:2 G5:1 E5:1 D5:1 C5:1:-5 | D5:3.5:-2 A4:1.5:-7 G4:2:-9 _:1"
    p("pipe", 5, hook, 64)
    pluck(s, "harp", 5, 12, "01-42-53 0-13-24- 0-2431-2 04--12--", 62)
    bass(s, 5, 12, 54, kind=[0, 3, 1, 0])
    line(s, "viola", 6, "F3,A3 G3,C4 D4 D4,F4 C4,A3 G3,Eb4 D4,A3", 48)
    p(
        "reed",
        9,
        "_:1 F4:1 Bb4:1.5 C5:0.5 D5:3 _:1 | A4:3 G4:1 F4:2 C4:2:-3 | Eb4:1 G4:1 C5:3 Bb4:1 G4:1.5 _:0.5 | A4:2 G4:2 D4:2:-6 _:2",
        61,
    )
    p(
        "pipe",
        10,
        "_:4 C5:1 D5:2 F5:1:-4 | G5:2 Eb5:1 D5:1 C5:2:-4 _:2 | _:1 D5:2 G5:1 A5:2:-4 _:2",
        55,
    )
    pluck(s, "lute", 13, 20, "0-132-4- 0-24-31- 0-124-3- 02-4--1-", 61, 1, 0.65)
    line(s, "bow", 13, "G2 Bb2 C3,E3 F3,D3 Bb2,F3 Eb3,G3 C3,Eb3 D3", 58)
    p(
        "viola",
        13,
        "D4:1 G4:2 A4:1 F4:1 E4:1 D4:2 | Bb3:2 D4:1 F4:1 G4:2 D4:2 | C4:2 E4:2 G4:3 E4:1 | F4:4 C4:2 _:2 | F4:1 D4:2 Bb3:1 F4:1.5 G4:0.5 F4:2 | Eb4:3 D4:1 Bb3:3 _:1 | C4:2 Eb4:2 G4:2 C5:2 | A4:3 G4:1 D4:2 _:2",
        62,
    )
    p(
        "pipe",
        15,
        "_:4 C5:1 E5:1 G5:2 | A5:1.5 G5:0.5 F5:3 A4:1 C5:1 _:1 | D5:2 Bb4:3 F5:2 _:1 | G5:2 F5:1 Eb5:2 D5:1 Bb4:1 _:1 | C5:1 Eb5:2 G5:1 C6:1.5 Bb5:0.5 G5:2 | A5:3 G5:1 D5:2:-6 _:2",
        59,
    )
    for m in [17, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28]:
        roll(s, "harp", m, "01234", 68 if m < 25 else 61)
    bass(s, 21, 28, 65, kind=[0, 2, 0, 3])
    line(s, "viola", 21, "G3,Bb3 D4 F4,C4 Bb3,D4 Eb4,C4 D4,Bb3 C4,E4 D4", 59)
    p(
        "horn",
        21,
        "Bb3:2 Eb4:3 D4:1 Bb3:2 | F3:2 Bb3:4 D4:2 | C4:3 A3:1 F3:2 A3:2 | G3:6 _:2 | G3:2 C4:2 Eb4:3 D4:1 | Bb3:4 G3:2 _:2 | A3:2 E4:2 C4:3 A3:1 | D4:4 A3:2:-6 _:2",
        65,
    )
    p(
        "pipe",
        22,
        "_:3 D5:1 F5:2 D5:1 Bb4:1 | C5:2 A4:1 C5:1 F5:2 A5:2 | Bb5:3 A5:1 G5:2:-3 _:2 | G5:2 Eb5:1 C5:1 D5:1 Eb5:1 G5:2 | D5:4 Bb4:2 _:2",
        61,
    )
    pluck(s, "harp", 29, 36, "01-42--1 02-31-2- 0-21-34- 0-1--2--", 56)
    p("pipe", 29, hook, 58)
    line(s, "bow", 29, "G2 F2 C3 G2 Bb2 C3 D3 G2", 50)
    p(
        "reed",
        31,
        "C4:3 G4:1 E4:2 C4:2 | D4:3 G4:3 _:2 | Bb4:2 D5:2 F5:2 D5:2 | C5:3 Bb4:1 G4:3 _:1 | A4:2 D5:3 A4:1 G4:2 | G4:5 _:3",
        59,
    )
    p(
        "pipe",
        33,
        "_:4 Bb4:1 D5:1 F5:2 | Eb5:3 G5:1 C5:3 _:1 | D5:1 G5:2 A5:1 G5:1 D5:2 _:1 | G4:4 _:4",
        53,
    )
    for m in range(37, 41):
        roll(s, "harp", m, "0124", 56)
    line(s, "viola", 37, "G3 A3 D4 Bb3", 42)
    p("horn", 37, "_:2 G3:2 Bb3:3 _:1 | A3:3 F3:2 _:3 | G3:5 _:3 | -", 44)
    return s


def farm():
    s = Score(
        "K1.08D",
        "Flax in the Wind",
        6,
        136,
        "g f j u   g f c g   b f x r   g c f g   g i j u   b f g d   x g r g   c b a r   e b f g   x i d g   c f k b   x g r v   g f c g   b f x g   e f j u   i x r g",
        {
            1: "In the yard",
            5: "Flax in the wind",
            17: "Across the field",
            29: "The well",
            33: "Hay wain",
            45: "The gate",
            49: "Return",
            57: "Last sheaf",
        },
        2.12,
    )
    p = s.melody
    s.gain = {"lute": 2.1, "reed": -1.6, "tap": -4, "pipe": -0.7}
    for lo, hi, v, pat in [
        (1, 16, 63, "014321 012432 013241 0-421-"),
        (17, 28, 58, "01-324 0-2413 01-432 023-1-"),
        (29, 32, 58, "0-31-- 012-31"),
        (33, 48, 66, "041231 012431 013421 0-41-2"),
        (49, 56, 60, "014321 012432 013241 0-421-"),
        (57, 64, 55, "0124-2 0-21-3 0-412- 01--2-"),
    ]:
        pluck(s, "lute", lo, hi, pat, v, 0.99, 1)
    line(s, "viola", 1, "- F3 G3,A3 D4", 49)
    p("pipe", 2, "_:3 C5:1 A4:1 C5:1 | E5:2 D5:1 C5:2 _:1 | D5:2 G4:2 _:2", 49)
    bass(s, 5, 16, 50, kind=[3, 2, 1, 3])
    hook = "D4:1 G4:1.5 A4:0.5 F4:1 E4:1 D4:1 | C4:2 F4:1 A4:1.5 G4:0.5 F4:1 | E4:1 G4:2 A4:1 G4:1 E4:1 | D4:2.5 Bb3:0.5 G3:2 _:1"
    p("reed", 5, hook, 62)
    p(
        "reed",
        9,
        "Bb3:1 D4:2 F4:1 G4:1 Bb4:1 | A4:2 G4:1 F4:1 C4:2 | Eb4:1 G4:2 C5:1.5 Bb4:0.5 G4:1 | A4:3 G4:1 D4:1 _:1 | G4:1 Bb4:1 A4:1 G4:1 F4:1 D4:1 | E4:2 G4:1 C5:2 E4:1 | F4:2 A4:1 C5:1 A4:1 F4:1 | G4:4 _:2",
        63,
    )
    p(
        "pipe",
        11,
        "_:3 G5:2 Eb5:1 | D5:3 _:3 | _:3 D5:1 G5:1 Bb5:1 | G5:2 E5:1 C5:2 _:1 | C5:1 F5:1 G5:1 A5:2 F5:1 | D5:2 G5:2 _:2",
        52,
    )
    line(s, "viola", 13, "Bb3,D4 G3,C4 A3,F3 D4", 50)
    # Pizzicato answers the plucked courses on the offbeats.
    for m in list(range(17, 29)) + list(range(37, 45)):
        a = chords[s.form[m - 1]]
        for j in [0.05, 3.04, 5.08] if m % 4 != 0 else [0.04, 3.04]:
            s.note(
                "pizz",
                m,
                j,
                a[2 if j < 1 else 3 if j < 4 else 1],
                0.85,
                56 if j < 1 else 45,
            )
    p(
        "pipe",
        17,
        "G5:1 A5:1 Bb5:1 D6:1:-4 Bb5:1 A5:1 | G5:1.5 F5:0.5 D5:1 Bb4:2 D5:1 | E5:2 G5:1 E5:1 D5:1 C5:1 | D5:3 _:2 A4:1 | Bb4:1 D5:2 F5:2 G5:1 | A5:2 G5:1 C5:2 A4:1 | Bb4:1 D5:1 G5:1 A5:1 Bb5:1 G5:1 | F5:2 A4:1 D5:2 _:1",
        61,
    )
    p(
        "reed",
        21,
        "D4:3 Bb3:2 D4:1 | C4:2 F4:1 A4:3 | G4:3 D4:2 Bb3:1 | A3:3 _:3 | C4:1 Eb4:2 G4:1 Bb4:1 C5:1 | D5:2 Bb4:1 G4:2 D4:1 | A4:2 D4:1 G4:1 A4:1 D4:1 | G4:3 _:3",
        57,
    )
    for m in [25, 26, 27, 28, 29, 30, 31, 32, 45, 46, 47, 48, 57, 58, 59, 60]:
        roll(s, "harp", m, "01234", 56)
    line(s, "bow", 29, "C3 Bb2 A2 D3", 48)
    p(
        "viola",
        29,
        "G3:2 C4:1 E4:2 G4:1 | F4:2 D4:1 Bb3:3 | A3:1 C4:1 E4:1 A4:2 G4:1 | D4:4 _:2",
        58,
    )
    bass(s, 33, 48, 60, kind=[2, 2, 1, 3])
    line(
        s,
        "viola",
        33,
        "G3,Bb3 D4,F4 C4,A3 Bb3,D4 C4,Eb4 D4,G4 F4,A3 Bb3 G3,E4 F4,C4 Bb3,F4 D4,Bb3 C4,Eb4 D4,Bb3 A3,D4 F#4",
        54,
    )
    p(
        "pipe",
        33,
        "Bb4:1 Eb5:2 G5:2 Bb5:1 | D6:2 C6:1 Bb5:1 F5:2 | A5:1 G5:1 F5:1 C5:2 A4:1 | G4:2 D5:2 _:2 | G5:1 Eb5:2 C5:2 D5:1 | G5:3 Bb4:2 D5:1 | F5:2 E5:1 D5:2 A4:1 | G4:3 _:3",
        62,
    )
    p(
        "reed",
        33,
        "G4:2 Bb4:1 Eb5:2 D5:1 | Bb4:3 D4:2 F4:1 | C5:3 A4:2 C4:1 | D4:3 G4:2 _:1 | - | - | _:3 A4:2 F4:1 | G4:2 D4:1 Bb3:2 _:1 | E4:1 G4:2 A4:1 G4:1 C5:1 | A4:2 F4:1 C4:2 F4:1 | D4:1 F4:2 Bb4:2 A4:1 | F4:3 D4:2 Bb3:1 | C4:2 Eb4:1 G4:2 C5:1 | Bb4:2 G4:1 D4:2 G4:1 | A4:2 G4:2 D4:2 | F#4:3 _:3",
        63,
    )
    line(s, "horn", 41, "C4 A3 Bb3 D4 C4 G3 A3 D4", 52)
    for m in list(range(9, 16)) + list(range(33, 48)):
        s.note("tap", m, 0.025, 1, 0.7, 50)
        if m % 4 != 0:
            s.note("tap", m, 3.04, 1, 0.6, 43)
    p("reed", 49, hook, 58)
    bass(s, 49, 56, 53, kind=[3, 2, 1, 3])
    p(
        "pipe",
        53,
        "F5:1 Bb5:2 A5:1 G5:1 F5:1 | A5:2 F5:1 C5:2 A4:1 | G4:1 C5:2 Eb5:1 D5:1 C5:1 | D5:2 G5:3 _:1 | Bb4:1 Eb5:2 G5:2 F5:1 | C5:2 A4:1 F4:2 A4:1 | G4:2 E5:1 D5:2 C5:1 | D5:4 _:2",
        55,
    )
    line(s, "bow", 57, "Eb3 F3 G3 G2 Bb2 C3 D3 G2", 47)
    p(
        "reed",
        61,
        "_:1 D4:1 G4:2 Bb4:1 G4:1 | Eb4:2 G4:1 C4:2 _:1 | D4:2 G4:1 A4:1 G4:1 D4:1 | G4:3 _:3",
        50,
    )
    return s


def memory():
    s = Score(
        "K1.07N",
        "The Road Remembered",
        6,
        124,
        "u h e u   g f x u   i f e d  x i r g   e k x r  g h e g   j f x r   g f x u   e h r u",
        {
            1: "A light in the valley",
            5: "Footsteps",
            13: "Stones",
            17: "The cello",
            25: "On the hill",
            29: "Return",
            33: "Mist",
        },
        3.44,
    )
    p = s.melody
    s.gain = {"guitar": 0.7, "pipe": -1.6, "harp": -3.1, "bow": -1.6}
    pluck(
        s,
        "guitar",
        1,
        12,
        "0-214- 01--32 021-4- 0--13- 0-412- 031-2- 02-4-3 01--2-",
        56,
        1.31,
    )
    p("bow", 2, "_:3 D3:2 F3:1 | G3:3 Bb3:1 G3:1.75 _:0.25 | D3:3 _:3", 51)
    refrain = "_:1 D5:1 Bb4:1 G4:2 A4:1 | C5:3 A4:1 F4:1 _:1 | G4:1.5 Bb4:0.5 C5:1 Eb5:2 D5:1 | A4:1 G4:3:-5 _:2"
    p("pipe", 5, refrain, 53)
    line(s, "bow", 5, "G2 F2 C3 D3,_ Bb2,D3 A2 Eb3 A2,D3", 50)
    p(
        "harp",
        9,
        "D4:3 F4:1 Bb4:1 D5:1 | C5:2 F4:1 A4:2 C5:1 | G4:2 Bb4:1 G4:1 Eb4:1 D4:1 | A3:2 F4:1 D4:1 _:2",
        57,
    )
    for m in (13, 14, 15, 16, 21, 23, 27, 28, 33, 35, 36):
        roll(s, "guitar", m, "01234" if m % 2 else "0123", 51, 0.06)
    p(
        "viola",
        13,
        "_:1 G3:2 C4:2 G3:1 | D4:3 Bb3:1 G3:2 | A3:1 D4:2 E4:1 D4:1 _:1 | Bb3:2 G3:2 _:2",
        51,
    )
    pluck(
        s,
        "harp",
        17,
        24,
        "01-34- 0-3-21 0-12-4 01-42- 0--12- 021-4- 0-2-31 0-1---",
        54,
        1.24,
    )
    p(
        "bow",
        17,
        "G3:2.5 Bb3:0.5 Eb4:1 D4:1 Bb3:1 | F3:2 Bb3:1 A3:1 F3:2 | Eb3:1 G3:2 C4:2 Bb3:1 | A3:3 D3:2 _:1 | G2:2 D3:1 G3:1.5 A3:0.5 Bb3:1 | A3:3 F3:1 D3:2 | Eb3:2 G3:1 Bb3:2 A3:1 | G3:3 D3:2 _:1",
        61,
    )
    line(s, "viola", 18, "D4 C4,Eb4 D4,_ Bb3 A3 G3 D4", 44)
    p(
        "pipe",
        21,
        "_:4 D5:1 G5:1 | A5:1.5 F5:0.5 E5:1 D5:2 _:1 | Bb4:2 Eb5:2 D5:1 Bb4:1 | G4:3 _:3",
        54,
    )
    pluck(
        s,
        "guitar",
        25,
        32,
        "0-1243 01-231 0-1-32 0-21-- 021-3- 0142-1 0-321- 01--2-",
        58,
        1.37,
    )
    p(
        "harp",
        25,
        "_:2 G4:1 E5:1 D5:1 G4:1 | A4:2 C5:1 F4:2 A4:1 | Eb4:1 G4:2 Bb4:1 G4:2 | D4:3 _:3",
        51,
    )
    p("pipe", 29, refrain, 48)
    line(s, "bow", 27, "C3 D3 G2 F2 Eb3,C3 G2 - D3 A2 G2", 47)
    p(
        "viola",
        33,
        "G3:2 Bb3:1 Eb4:1 D4:1 Bb3:1 | A3:3 F3:2 _:1 | G3:3 A3:1 D4:1 _:1 | D4:2 G3:2 _:2",
        43,
    )
    return s


def barn():
    s = Score(
        "K1.08N",
        "A Window in the Barn",
        8,
        118,
        "u j g d   g i j u   b f c d   e b x g   c b a r   g f x g   e k j d   g i j u   x g r u",
        {
            1: "Open strings",
            5: "The lamp",
            13: "After work",
            21: "Wind at the shutter",
            25: "A voice upstairs",
            29: "Reprise",
            33: "Ash",
        },
        2.37,
    )
    p = s.melody
    s.gain = {"guitar": 1.4, "viola": -0.55, "lute": -1.2}
    for first, last, v, arp in [
        (1, 12, 52, "012-3412 02-3142- 0124321- 0-132-1-"),
        (13, 20, 58, "01-3241- 0213412- 012-4312 021-4-1-"),
        (21, 24, 51, "0-124-3- 021-4-1-"),
        (25, 32, 55, "01-4231- 02-3412- 0124-31- 0-1-2-1-"),
        (33, 36, 49, "021-34-- 0-21-3-- 0-1--2-- 0-1-2---"),
    ]:
        pluck(s, "guitar", first, last, arp, v, 1.2, 0.43)
    p("viola", 3, "_:3 D4:1 G4:1.5 A4:0.5 F4:2 | E4:2 D4:3 A3:1 _:2", 48)
    tune = "Bb3:2 D4:1 G4:3 F4:1 D4:1 | G3:2 Bb3:2 D4:2.5 F4:0.5 G4:1 | E4:3 D4:1 C4:2 G3:2 | A3:2 D4:1 A3:1 G3:3 _:1"
    p("viola", 5, tune, 57)
    line(s, "bow", 6, "Bb2 C3,E3 G2 - C3 C3 D3,A2", 44)
    p(
        "lute",
        9,
        "_:1 D4:1 F4:2 Bb4:1 A4:1 F4:1 D4:1 | A4:2 F4:2 C4:2 _:1 C4:1 | E4:1 G4:1 C5:3 G4:1 E4:1 C4:1 | D4:3 A3:2 F4:1 D4:1 _:1",
        61,
    )
    p(
        "viola",
        12,
        "_:4 D4:1 F4:1 A4:1 F4:1 | G4:3 Bb4:1 Eb5:2 D5:1 Bb4:1 | F4:2 D4:2 Bb3:2 F4:1 D4:1 | Eb4:1 G4:2 Eb4:1 C4:3 Bb3:1 | D4:4 G3:2 _:2",
        60,
    )
    bass(s, 13, 20, 52, kind=[0, 3, 2, 3])
    p(
        "pipe",
        17,
        "E5:2 G5:1 E5:1 C5:2 G4:2 | Bb4:3 D5:1 F5:2 D5:1 Bb4:1 | C5:1 E5:2 C5:2 A4:2 G4:1 | A4:2 D5:3 _:3",
        48,
    )
    line(s, "viola", 17, "G3,C4 F4,D4 E4,C4 A3,D4", 48)
    p(
        "bow",
        21,
        "D3:1 G3:3 Bb3:2 A3:1 G3:1 | A3:2 C4:1 A3:2 F3:1 C3:2 | G3:2 Eb3:1 C3:1 G3:3 Eb3:1 | D3:3 G2:3 _:2",
        57,
    )
    for m in [21, 23, 24, 25, 26, 27, 28, 33, 35]:
        roll(s, "harp", m, "1234", 46, 4.04 if m < 25 else 0.02)
    p(
        "viola",
        25,
        "_:2 Bb3:1 Eb4:1 G4:2 Bb4:1 G4:1 | F4:3 D4:1 F4:2 Bb3:2 | C4:1 E4:1 G4:1 A4:1 C5:2 G4:1 E4:1 | F4:3 D4:3 A3:1 _:1",
        59,
    )
    p("viola", 29, tune, 51)
    line(s, "bow", 27, "C3 A2 G2 Bb2 C3,E3 G2", 48)
    p(
        "lute",
        33,
        "_:2 G4:1 Eb4:2 C4:1 G3:2 | Bb3:1 D4:2 G4:1 D4:3 _:1 | A3:2 D4:2 G4:1 A4:1 G4:1 D4:1 | G4:4 _:4",
        49,
    )
    return s


def threat():
    s = Score(
        "K1T",
        "Rustle Below the Ledge",
        8,
        42,
        "u p g z  e h x v  g p u z",
        {1: "A broken twig", 5: "Something close", 9: "At the edge"},
        2.68,
    )
    p = s.melody
    s.gain = {"pizz": 0.6, "pipe": -1.6, "bow": -1, "skin": 1.4}
    for m in range(1, 13):
        a = chords[s.form[m - 1]]
        pat = ["2--1--3-", "--1-23-1", "2-1--3-2", "-1-2----"][(m - 1) % 4]
        if 5 <= m < 9:
            pat = ["213--12-", "2-123-1-", "-2131-2-", "2-1---3-"][m - 5]
        for j, c in enumerate(pat):
            if c == "-":
                continue
            s.note(
                "pizz",
                m,
                j + 0.04,
                a[int(c)],
                0.72,
                53 + (7 if m in [5, 7, 8] else 0) - (6 if j % 2 else 0),
            )
    line(s, "bow", 1, "G2 G2 D3,_ D2 Eb2 D2 C3,A2 D3,_ G2 G2 D3,_ D2", 53)
    for m in [1, 3, 5, 6, 7, 9, 12]:
        s.note("skin", m, 0.015, 1, 1.3, 53 if m in [5, 9] else 40)
        if m in (3, 6, 7):
            s.note("tap", m, 5.08, 1, 0.53, 44)
    p(
        "pipe",
        1,
        "_:3 D5:1 G5:1.75 Ab5:0.25 G5:1 _:1 | _:2 Eb5:2 D5:1 C5:1 _:2 | _:1 D5:1 Bb4:1 G4:2 _:3 | -",
        50,
    )
    p(
        "viola",
        4,
        "_:1 D4:2 A3:2 _:3 | Bb3:4 Eb4:2 D4:2 | A3:3 F3:3 _:2 | G3:2 C4:2 Eb4:2 G4:1 Eb4:1 | D4:4 F#3:2 _:2",
        53,
    )
    p(
        "pipe",
        6,
        "_:4 A4:1 D5:2 F5:1 | G5:1.5 Ab5:0.5 G5:1 Eb5:1 D5:1 C5:1 _:2 | F#4:1 A4:1 D5:2 _:4 | _:2 Bb4:1 G4:1 D5:2 _:2 | _:3 Eb5:1 D5:1 C5:2 _:1",
        56,
    )
    p("horn", 8, "D3:4 A3:2 _:2 | G3:3 D3:2 _:3 | C3:3 Eb3:2 _:3 | D3:4 _:4", 45)
    line(s, "bass", 1, "G1 G1 _,D2 D2 Eb2 D2 C2 D2 G1 G1 _,D2 D2", 62)
    p("harp", 11, "G2:3 _:2 D4:1 A3:2 | D3:2 G3:1 C4:2 A3:1 _:2", 50)
    return s


def battle():
    s = Score(
        "K1F",
        "On the Stone Steps",
        8,
        72,
        "g g e r  g f x v   g b x h   e x r v   g e f g   x i a v   g f x g   e x v z",
        {
            1: "Draw",
            5: "Answer the call",
            9: "On the steps",
            17: "The horn",
            25: "Break through",
            29: "Turn",
        },
        1.93,
    )
    p = s.melody
    s.gain = {
        "horn": 1.6,
        "skin": 2,
        "shake": -3,
        "tap": -1.5,
        "viola": -0.4,
        "bow": 1.2,
    }
    for m in range(1, 33):
        a = chords[s.form[m - 1]]
        pattern = ["0-102-10", "0-20-10-", "0-10-21-", "0--1-2--"][(m - 1) % 4]
        if m > 16 and m <= 20:
            pattern = "0--1--2-"
        if m in (8, 16, 24, 32):
            pattern = "0-10-1--"
        for j, c in enumerate(pattern):
            if c == "-":
                continue
            n = key(a[int(c)])
            if n > 57:
                n -= 12
            s.note(
                "bow",
                m,
                j + 0.006,
                n,
                1.42 if pattern[j : j + 2].endswith("-") else 0.79,
                78 if j in (0, 3, 6) else 62,
            )
        if m < 9 or 13 <= m <= 16 or m > 24:
            for j in [0.04, 3.04, 6.03] if m % 4 else [0.04, 4.04]:
                s.note(
                    "pizz", m, j, a[3 if j == 3.04 else 2], 0.91, 67 if j < 1 else 58
                )
        for j in [0, 3, 6] if m % 2 else [0, 4, 5.5] if m % 4 else [0, 2.5, 4, 6.5, 7]:
            if m in [16, 24, 32] and j >= 5:
                continue
            s.note("skin", m, j + 0.012, 1, 1.2, 84 if j == 0 else 56 if j % 1 else 71)
        for j in [2, 5, 7] if m % 2 else [1, 3, 6]:
            if m % 8 == 0:
                continue
            s.note("tap", m, j + 0.038, 1, 0.46, 62 if j == 5 else 49)
        if m % 8 not in (0, 4):
            for j in [2.03, 6.04] if m % 2 else [3.05]:
                s.note("tamb", m, j, 1, 0.82, 73 if m > 16 else 65)
        if m % 4 == 0:
            s.note("shake", m, 4.05, 1, 2.46, 63)
    p(
        "horn",
        1,
        "G3:2 D3:1 G3:2 _:1 D4:2 | Bb3:2 G3:1 D3:2 _:3 | Eb3:2 G3:1 Bb3:3 G3:1 _:1 | A3:2 D4:2 G3:2 _:2",
        70,
    )
    slogan = "D4:1 G4:2 A4:1 F4:1 E4:1 D4:2 | A3:2 C4:1 F4:2 E4:1 C4:2 | Eb4:1 G4:1 C5:2 Bb4:1 G4:1 Eb4:2 | D4:2 A3:1 D4:2 F#4:1 _:2"
    p("viola", 5, slogan, 74)
    p(
        "pipe",
        5,
        "_:3 A5:1 F5:1 E5:1 D5:2 | _:3 F5:2 E5:1 C5:2 | Eb5:1 G5:1 C6:2 Bb5:1 G5:1 Eb5:2 | D5:3 _:5",
        59,
    )
    p(
        "reed",
        9,
        "G4:1 D5:2 Bb4:1 G4:1 D4:1 G4:2 | F4:1 Bb4:2 D5:2 C5:1 Bb4:2 | G4:1 Eb5:2 G4:1 C5:1 Bb4:1 G4:2 | F4:2 D4:1 A4:2 D5:1 F5:1 _:1 | Eb5:2 Bb4:2 G4:1 Bb4:1 Eb5:2 | C5:2 G4:1 Eb4:2 C4:1 G4:2 | D5:2 C5:1 A4:2 G4:1 D4:2 | F#4:2 A4:1 D5:2 _:3",
        68,
    )
    line(s, "viola", 9, "Bb3,D4 F4,D4 Eb4,C4 D4,A3 Bb3,G3 C4,Eb4 A3,D4 F#4,D4", 64)
    line(s, "horn", 13, "Eb3,Bb3 C4,G3 A3,D4 D3", 62)
    p(
        "horn",
        17,
        "D3:1 G3:2 A3:1 F3:1 E3:1 D3:2 | G3:3 Bb3:1 Eb4:2 D4:2 | C4:2 A3:1 C4:3 F3:2 | G3:3 Bb3:1 D4:2 _:2 | Eb4:2 D4:1 C4:2 G3:1 C4:2 | Bb3:3 G3:1 D3:2 G3:2 | A3:1 C4:1 E4:3 C4:1 A3:2 | D4:3 D3:2 _:3",
        75,
    )
    p(
        "viola",
        17,
        "Bb3:2 D4:1 G4:2 D4:1 G4:2 | Eb4:1 G4:2 Bb4:2 G4:1 Eb4:2 | F4:3 C4:1 A3:2 C4:2 | G4:2 D4:1 Bb3:2 D4:1 G4:2 | G4:2 Eb4:1 C4:2 Eb4:1 G4:2 | D4:1 G4:3 D4:1 Bb3:1 G3:2 | A3:1 C4:1 E4:1 A4:1 C5:2 E4:2 | F#4:2 D4:2 A3:1 _:3",
        69,
    )
    p(
        "pipe",
        21,
        "_:3 G5:1 C6:2 Bb5:1 G5:1 | D5:2 G5:1 A5:1 Bb5:2 G5:2 | E5:2 A5:1 C6:2 A5:1 E5:2 | F#5:2 D5:3 _:3",
        64,
    )
    p("viola", 25, slogan.rsplit("|", 1)[0] + "| D4:2 Bb3:1 G3:3 D4:2", 75)
    p("pipe", 25, slogan.rsplit("|", 1)[0] + "| D4:2 Bb3:1 G3:3 D4:2", 63, 12)
    p(
        "horn",
        25,
        "G3:3 D3:1 G3:2 _:2 | F3:3 A3:1 C4:2 _:2 | C3:2 G3:1 C4:2 Eb4:1 C4:2 | Bb3:2 G3:3 _:3 | G3:2 Bb3:1 Eb4:2 D4:1 Bb3:2 | C4:3 G3:1 Eb3:2 G3:2 | D3:2 A3:2 D4:2 F#3:2 | G3:3 D3:2 _:3",
        71,
    )
    line(s, "bass", 1, "G1 _,G1 Eb2 D2 G1 F1 C2 D2 G1 Bb1 C2 D2 Eb2 C2 D2 D2,_", 60)
    line(s, "bass", 17, "G1 Eb2 F1 G1 C2 Bb1 A1 D2,_ G1 F1 C2 G1 Eb2 C2 D2 D2,_", 63)
    line(s, "viola", 29, "G4,Bb4 Eb4,C4 F#4,A3 D4,_", 65)
    return s


cues = {
    "K1.07D": road,
    "K1.07N": memory,
    "K1.08D": farm,
    "K1.08N": barn,
    "K1T": threat,
    "K1F": battle,
}

# Centimetres in NEWWORLD. Farm boxes adjusted to stop before the road to the city.
bounds = {
    "K107": [
        ((12700, 1150, -25200), (18100, 3050, -20800)),
        ((17800, 1800, -25200), (23200, 3970, -22320)),
        ((20300, 2290, -22400), (24200, 3950, -20600)),
        ((22900, 2770, -23300), (24500, 3920, -21700)),
    ],
    "K108": [
        ((11718, 975, -18714), (19495, 2631, -11326)),
        ((8500, 410, -15000), (13179, 2328, -10800)),
        ((11100, 860, -20800), (15700, 2470, -16600)),
        ((10200, 1180, -23100), (12800, 2300, -18300)),
    ],
}


def write_overlay(work, stage):
    """Leave the stage without a music overlay until the six masters are complete."""
    doc = {"themes": {}, "areas": [], "phraseEndsMs": {}}
    info = {name: json.loads((work / f"{name}.json").read_text()) for name in cues}
    for tag, boxes in bounds.items():
        for lo, hi in boxes:
            doc["areas"].append(
                {"world": "NEWWORLD.ZEN", "tag": tag, "min": list(lo), "max": list(hi)}
            )
        for day, suffix in [("DAY", "D"), ("NGT", "N")]:
            cue = "K1." + tag[-2:] + suffix
            # The K1 soloists leave room for a fade just before each two-bar cadence.
            doc["phraseEndsMs"][cue + ".wav"] = [
                ms - 470 for ms in info[cue]["barMs"][2::2]
            ]
            for kind, name in [("STD", cue), ("THR", "K1T"), ("FGT", "K1F")]:
                doc["themes"][f"{tag}_{day}_{kind}"] = {
                    "file": name + ".wav",
                    "vol": 0.86,
                    "loop": True,
                    "loopStartMs": 0,
                    "loopEndMs": info[name]["duration"] * 1000,
                    "transSubType": "MEASURE" if kind == "STD" else "BEAT",
                }
    schema = (
        Path(__file__).resolve().parents[3] / "sdk/v3/schemas/media/music.schema.json"
    )
    jsonschema.validate(doc, json.loads(schema.read_text()))
    out = stage / "music.d"
    out.mkdir()
    (out / "k1.json").write_text(json.dumps(doc, indent=2) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version", help="New take name, e.g. v1.1")
    parser.add_argument(
        "cues",
        nargs="*",
        metavar="CUE",
        help="Optional subset for a draft: " + ", ".join(cues),
    )
    parser.add_argument(
        "--bank", type=Path, help="Directory of pinned WAV sources. Omit for MIDI only."
    )
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", args.version):
        parser.error("Use a take name without path separators")
    for cue in args.cues:
        if cue not in cues:
            parser.error(f"Unknown K1 cue: {cue}")
    base = Path.home() / ".local/share/gothic-ai"
    work = base / "music/compositions" / f"k1-{args.version}"
    stage = base / "content-staging" / f"music-k1-{args.version}"
    full = bool(args.bank and not args.cues)
    if work.exists() or (full and stage.exists()):
        parser.error("Take already exists. Choose a new version.")
    if args.bank:
        load_bank(args.bank)
    work.mkdir(parents=True)
    audio = None
    if args.bank:
        audio = stage / "music" if full else work
        if full:
            stage.mkdir(parents=True)
            audio.mkdir()
    print("Working directory:", work, flush=True)
    for cue in args.cues or cues:
        cues[cue]().render(work, audio)
    if full:
        write_overlay(work, stage)
        print("Staged content:", stage)


if __name__ == "__main__":
    main()
