# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "mido==1.3.3", "numpy==2.5.5", "pyloudnorm==0.2.0",
#     "scipy==1.18.1", "soundfile==0.14.0",
# ]
# ///
"""First Glint, S01. Two through-composed scores for the start of the game."""

from start_ensemble import perform

# Bar lengths in seconds, with a slight push into bar 11. Leave the room audible.
FULL = [2.41, 2.38, 2.39, 2.42, 2.37, 2.34, 2.32, 2.28, 2.22, 2.27, 2.47, 2.52, 2.43, 2.37, 2.34, 2.46, 2.52]
FULL.append(43.14268 - sum(FULL))
SHORT = [2.5, 2.55, 2.95]
SECTIONS = {
    1: "The seal",
    5: "The lower voices",
    9: "Ascent",
    11: "First glint",
    13: "The echo",
    17: "After the last step",
}


# Quarter-note offsets inside one-based bars. Separate simultaneous pitches with /.
def score(short):
    events = []

    def p(part, bar, at, notes, dur, vel):
        for pitch in notes.split("/"):
            events.append((part, bar, at, pitch, dur, vel))

    def sweep(bar, at, chord, vel):
        for j, n in enumerate(chord.split()):
            p("harp", bar, at + j * 0.079, n, 2.62 - 0.16 * j, vel - j * 3)

    def hit(part, bar, at, v, d=1):
        p(part, bar, at, "C3", d, v)

    def seal(bar, v):
        hit("drum", bar, 0, v, 3.8)
        hit("hide", bar, 0.064, v - 15, 1.4)
        hit(
            "breath",
            bar,
            0.64 if bar % 4 == 1 else 0.91,
            v - (15 if bar % 4 == 1 else 24),
            0.72 if bar % 4 == 1 else 0.5,
        )
        hit("hand", bar, 1.46, v - 17, 0.72)
        hit("hide", bar, 1.52, v - 8, 1.31)
        hit("hand", bar, 2.79, v - 27, 0.58)
        hit("hide", bar, 3.02, v - 20, 1.04)

    if short:
        # A self-contained cadence, with time for the horn and harp to fall away.
        seal(1, 89)
        sweep(1, 0.22, "G2 D3 G3 D4", 77)
        p("bass", 1, 0.04, "G1", 6.4, 61)
        p("bow", 1, 0.10, "G2/D3", 4.35, 54)
        p("horn", 1, 0.42, "D3", 1.56, 77)
        p("horn", 1, 2, "G3", 1.46, 82)
        p("horn", 1, 3.48, "A3", 0.98, 80)
        p("horn", 2, 0.5, "F3", 0.86, 74)
        p("horn", 2, 1.38, "E3", 0.58, 66)
        p("horn", 2, 2, "D3", 2.5, 72)
        p("choir", 1, 1, "D3/G3", 3.42, 52)
        p("choir", 2, 0.13, "C3/F3/A3", 1.77, 59)
        p("choir", 2, 2, "G2/D3/G3", 2.2, 56)
        p("viola", 1, 1.15, "Bb3", 2.79, 60)
        p("viola", 2, 0.02, "A3", 1.94, 58)
        p("viola", 2, 2, "G3", 2.24, 57)
        hit("iron", 2, 0.13, 39, 2)
        hit("drum", 2, 2, 72, 2.7)
        p("bow", 2, 2.07, "G2/D3", 2.2, 52)
        sweep(2, 2.03, "G2 D3 G3 D4 G4", 76)
        return events

    # Bass is deliberately absent in the two beats before the crest.
    for b, n, d, v in [
        (1, "D2", 7.36, 62),
        (3, "C2", 3.85, 59),
        (4, "Bb1", 1.96, 64),
        (5, "G1", 7.56, 72),
        (7, "Eb2", 3.84, 65),
        (8, "C2", 3.64, 68),
        (9, "Bb1", 3.91, 71),
        (10, "D2", 2.06, 78),
        (11, "G1", 6.94, 87),
        (13, "D2", 4.82, 61),
        (15, "G1", 3.27, 55),
    ]:
        p("bass", b, 0.04, n, d, v)

    def row(part, b, v, spec):
        for step in spec.split():
            at, n, d, *accent = step.split(":")
            p(part, b, float(at), n, float(d), v + (int(accent[0]) if accent else 0))

    def chords(part, first, series):
        for i, (ns, v) in enumerate(series):
            if ns:
                p(part, first + i, 0.07, ns, 3.91, v)

    chords(
        "bow",
        1,
        [
            ("D3/A3", 54),
            ("D3", 59),
            ("C3/G3", 57),
            ("Bb2", 62),
            ("G2/D3", 65),
            ("D3", 60),
            ("Eb3/Bb3", 62),
            ("C3/G3", 63),
            ("Bb2/F3", 64),
        ],
    )
    row("bow", 4, 57, "2:A2/E3:1.75")
    row("bow", 10, 72, "0:D3/A3:1.78 2:Eb3:0.83 3:F#3:0.54")
    row("bow", 11, 78, "0:G2/D3:5.74")
    row("bow", 12, 66, "2:G2/C3:1.68")
    row("bow", 13, 54, "0.12:D3:5.6")
    row("bow", 15, 47, "0.12:G2:3.26")
    row("viola", 1, 56, "1.64:F4:2.28 3.97:E4:2.18")
    row("viola", 2, 54, "2.28:Eb4:1.54")
    row("viola", 3, 60, "0.06:D4:1.87 2.04:C4:1.86")
    row("viola", 4, 57, "0.09:D4:1.82 2.02:C#4:1.68")
    # Six notes from K1 in the horn, now with a long rising fourth.
    row("horn", 2, 66, "0.52:D3:1.39:-5 2:G3:1.88:3")
    row("horn", 3, 72, "0.07:A3:2.18 2.40:F3:1.49:-6")
    row("horn", 4, 60, "0.04:E3:1.23 1.53:D3:1.83")
    sweep(1, 0.32, "D2 A2 D3 A3", 74)
    sweep(3, 3.22, "C3 G3 D4", 53)
    row("harp", 4, 56, "2.65:A2:2 3.13:E3:1.68 3.57:A3:1.7")
    # Untexted voices open from a unison. The upper parts move against the bass.
    row("choir", 3, 47, "0.34:G3:3.49")
    row("choir", 4, 51, "0.06:F3:1.88 2:A2/E3:1.81")
    chords(
        "choir",
        5,
        [("G2/D3/Bb3", 65), ("G2/E3/Bb3", 58), ("Eb3/G3/Bb3", 65), ("C3/G3/C4", 64), ("Bb2/F3/D4", 66)],
    )
    row("choir", 10, 69, "0:D3/A3/C4:1.95 2:D3/F#3/A3:1.24")
    row("choir", 11, 85, "0.04:G2/D3/Bb3/D4:3.82")
    row("choir", 12, 71, "0.05:G3/Bb3/E4:1.86 2:G3/C4/Eb4:1.78:-3")
    row("choir", 13, 52, "0.04:D3/A3/D4:3.24")
    row("viola", 5, 71, "0.04:D4:2.28 2.51:G4:1.42 4.03:A4:1.85 6:F4:1.19:-3 7.24:E4:0.69:-8")
    row("viola", 7, 68, "0.04:Eb4:2.95 3:D4:0.82 4:C4:2.11 6.24:G3:1.6")
    row("viola", 9, 66, "0:D4:1.94 2:F4:1.39 3.51:Eb4:0.41 4:D4:1.84 6:C4:0.92 7:A3:0.55")
    row("viola", 11, 73, "0.04:Bb3/D4:3.73 4:C4:1.85 6:Bb3:1.79")
    row("viola", 13, 52, "0:A3:4.7")
    row("vlnf", 5, 48, "1.62:D5:2.32 4.03:C5:1.91 6.04:A4:1.73")
    row("vlnf", 7, 57, "0.18:Bb4:2.73 3:D5:0.88 4:Eb5:2.33 6.51:G5:1.29:2")
    row("vlnf", 9, 67, "0.04:F5:1.34 1.5:D5:1.32:-6 3:Bb4:0.86:-8")
    row("vlnf", 10, 68, "0:A4:1.86 2:Eb5:0.76 3:F#5:0.54:5")
    row("vlnf", 11, 78, "0:G5:2.28 2.44:D5:1.3:-5 4:Bb4:1.88:-7 6:C5:1.59:-8")
    row("horn", 6, 59, "0.05:G3:1.84 2:C4:1.92")
    row("horn", 7, 64, "0.04:Bb3:2.43 2.58:A3:1.25 4:G3:3.39")
    row("horn", 9, 69, "0:F3:1.48 1.56:Bb3:1.3:5 3:C4:0.88:3")
    row("horn", 10, 76, "0:D4:1.94 2:A3:1.39:-5")
    row("horn", 11, 83, "0.03:G3/D4:3.68 4:G3/C4:1.7:-9 6:G3:1.58:-15")
    row("horn", 13, 54, "0.22:D3:1.7 2.1:G3:2.66")
    row("harp", 13, 64, "0.12:D3:3.7 0.29:A3:3.3 0.43:D4:3")
    row("harp", 14, 54, "2.03:A3:2.4 3.02:F3:1.79 3.54:E3:1.52 4.24:D3:3.6")
    sweep(16, 2, "G2 D3 G3", 52)
    p("harp", 17, 0.05, "D4", 1.64, 36)

    for b, v in [(1, 108), (3, 91), (5, 100), (7, 91), (9, 101), (13, 95), (15, 74)]:
        seal(b, v)
    for b, v in [(2, 69), (4, 53), (6, 68), (8, 76), (14, 63)]:
        if b in [2, 8, 14]:
            hit("air", b, 1.97, v - (2 if b == 2 else 8), 1.22)
        hit("iron", b, 2.10, v - 9, 1.32)
        hit("hand", b, 3.49, v - 17, 0.61)
    for b, pattern, v in [
        (4, "----x-x-x-xXx---", 55),
        (5, "-x--x-xx--X-x---", 52),
        (6, "X---xx--X-xX-xx-", 59),
        (7, "----X--Xx-xx--x-", 54),
        (8, "x--x-x-xX-x-x-xx", 67),
        (9, "X-xxX-xXxxX-xxx-", 66),
        (10, "XxXxxxXxxX------", 73),
        (14, "x---x-x---X-x-x-", 51),
        (15, "--xXxxX-x-x--xx-", 49),
        (16, "----X--x---x----", 41),
    ]:
        for i, x in enumerate(pattern):
            if x != "-":
                hit("sand", b, i / 4, v + (10 if x == "X" else -6) - [0, 3, 7, 0][i % 4], 0.58)
    for b, positions, v in [
        (2, [0, 1.52], 55),
        (4, [0.48, 1.0, 3.02], 58),
        (6, [0, 0.82, 1.49, 2.96], 61),
        (8, [0, 1.02, 1.52, 3.05], 69),
        (9, [2, 2.38, 3.5], 67),
        (10, [0, 0.48, 1.47, 2, 2.37], 80),
        (14, [0.09, 1.54], 52),
        (16, [0, 0.86, 1.54, 3.04], 48),
        (17, [0.5, 1.5], 35),
    ]:
        for j, t in enumerate(positions):
            hit("hide", b, t, v - [0, 8, 2, 12, 16][j], 0.96)
    row("choir", 6, 54, "0.12:D4:1.75 2:C4:1.6")
    row("choir", 7, 55, "0.05:Eb4:2.85 3.04:D4:1.47")
    row("choir", 9, 53, "0.25:F4:2.96")
    row("choir", 11, 69, "0.02:G4:2.39 2.45:F4:1.27")
    hit("gong", 1, 0.09, 54, 6)
    hit("gong", 5, 0.08, 56, 5.4)
    for b, t, n, v in [
        (4, 2.03, "A2", 63),
        (6, 0.09, "D2", 60),
        (7, 0, "Eb2", 73),
        (8, 2.98, "C2", 67),
        (9, 0.09, "Bb2", 74),
        (9, 2.8, "F2", 71),
        (10, 0.03, "D2", 75),
        (10, 1.62, "A2", 69),
        (10, 2, "D2", 73),
        (10, 2.49, "D2", 80),
        (11, 0, "G2", 96),
        (12, 2, "C2", 68),
        (13, 0.08, "D2", 78),
    ]:
        p("kettles", b, t, n, 0.44 if b == 10 and t == 2 else 1.63, v)
    hit("air", 10, 0.08, 54, 1.88)
    hit("breath", 10, 2.56, 68, 0.76)
    hit("drum", 11, 0, 110, 4.2)
    hit("gong", 11, 0.02, 72, 7.15)
    hit("crash", 11, 0.046, 83, 6.37)
    hit("drum", 12, 1.99, 76, 1.8)
    hit("iron", 14, 2.42, 39, 2)
    hit("drum", 16, 1.48, 53, 2.75)
    return events


if __name__ == "__main__":
    perform(
        [
            ("S01", FULL, SECTIONS, score(False)),
            ("S01-short", SHORT, {1: "Call", 2: "Answer", 3: "Decay"}, score(True)),
        ]
    )
