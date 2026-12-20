"""Render original loop scores in eighth notes. The local sample bank is optional for MIDI."""

import hashlib
import json
import re
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

import mido
import numpy as np
import pyloudnorm as LU
import soundfile as sf
from scipy import signal

S = 48000
T = 480


def key(n):
    if isinstance(n, int):
        return n
    if not re.fullmatch(r"[A-G][#b]?[0-9]", n):
        raise ValueError(f"Unknown note: {n}")
    return (
        (int(n[-1]) + 1) * 12 + "C D EF G A B".index(n[0]) + n.count("#") - n.count("b")
    )


# Program, pan, wet, high cut, attack, release, section trim
cfg = {
    "bass": (43, 0.04, 0.26, 1650, 0.185, 0.29, -2.3),
    "pipe": (74, -0.12, 0.51, 7000, 0.056, 0.127, -4.7),
    "reed": (68, 0.11, 0.44, 4440, 0.047, 0.13, -6.8),
    "horn": (60, 0.21, 0.65, 3220, 0.19, 0.32, -4.9),
    "viola": (41, 0.24, 0.52, 5460, 0.25, 0.33, -5.9),
    "bow": (42, -0.19, 0.43, 4500, 0.23, 0.33, -3.3),
    "pizz": (45, 0.18, 0.38, 6140, 0.001, 0.18, -1.1),
    "harp": (46, -0.31, 0.48, 8030, 0.001, 0.43, -2.5),
    "lute": (24, -0.24, 0.32, 6790, 0.001, 0.24, -3.7),
    "guitar": (24, -0.18, 0.40, 7210, 0.001, 0.31, -2.1),
    "wire": (25, 0.34, 0.45, 6290, 0.001, 0.21, -6.1),
    "skin": (41, 0.04, 0.32, 3750, 0.0007, 0.34, -0.3),
    "tap": (60, 0.27, 0.25, 4800, 0.0008, 0.16, -6),
    "tamb": (54, 0.34, 0.36, 10700, 0.0004, 0.28, -13),
    "shake": (82, -0.29, 0.31, 9900, 0.002, 0.21, -14),
}
drums = ["skin", "tap", "tamb", "shake"]
long = ["bass", "pipe", "reed", "horn", "bow", "viola"]
bank = defaultdict(dict)


def load_bank(folder):
    """Check all sources before the first sound is written."""
    checked = defaultdict(dict)
    for line in Path(__file__).with_name("instruments.tsv").read_text().splitlines():
        name, digest, _ = line.split("\t")
        path = folder / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Instrument checksum mismatch: {path}")
        k, n = path.stem.split("_")
        # These two orchestral libraries label middle C an octave below the guitar.
        pitch = int(n) if k in drums else key(n) + (0 if k == "guitar" else 12)
        checked[k][pitch] = path
    source.cache_clear()
    bank.clear()
    bank.update(checked)


def filt(y, hz, kind="lowpass"):
    return signal.sosfilt(
        signal.butter(2, hz, kind, fs=S, output="sos"), y, axis=0
    ).astype("f")


@lru_cache(None)
def source(k, num):
    x, r = sf.read(bank[k][num], always_2d=True, dtype="float32")
    y = x.mean(1)
    if r != S:
        y = signal.resample_poly(y, S, r)
    y = filt(
        y,
        240
        if k in ("shake", "tamb")
        else 73
        if k in ("pipe", "reed", "viola", "wire")
        else 36,
        "highpass",
    )
    amp = abs(y[: len(y) // 48 * 48]).reshape(-1, 48).max(1)
    i = max(0, (np.argmax(amp > 0.035 * amp.max()) - 3) * 48)
    if k in ("viola", "bow"):
        i += int(0.122 * S)
    y = y[i:]
    seg = y[: int(S * (2.5 if k in long else 0.175))]
    return y / np.sqrt(np.mean(seg**2))


def draw(k, n, d, v, rng, rr):
    _program, _, _, cut, attack, rel, db = cfg[k]
    if k == "lute":
        # The second course follows the finger and rings a little sharp.
        x = draw("guitar", n, d * 0.88, v, rng, rr)
        y = draw("wire", n + 12 if n < 49 else n + 0.052, d * 0.89, v, rng, rr)
        lag = round(S * rng.uniform(0.009, 0.016))
        count = min(len(x) - lag, len(y))
        x[lag : lag + count] += y[:count] * 0.64
        return x * 0.86
    typ = "pizz" + str(1 + rr % 2) if k == "pizz" else k
    if k in drums:
        num = (2 if v > 70 else 1) if k == "tamb" else 1 + rr % 2
        scale = (
            {"skin": 0.69, "tap": 0.94, "tamb": 0.95, "shake": 0.87}[k]
        ) * rng.uniform(0.974, 1.023)
    else:
        num = min(bank[typ], key=lambda t: abs(n - t))
        scale = 2 ** ((n - num + rng.normal(0, 0.018)) / 12)
    y = source(typ, num)
    att = min(attack, 0.26 * d)
    rel = min(rel, 0.52 * d)
    count = min(round((d + rel) * S), int((len(y) - 2) / scale))
    t = np.arange(count) / S
    pos = t * S * scale
    if k in ("pipe", "reed"):
        pos += (
            S
            * scale
            * (
                -0.00028 * (1 - np.exp(-33 * t))
                + 0.000072 * np.sin(29 * t) * np.minimum(1, t * 1.6)
            )
        )
    pos = np.clip(pos, 0, len(y) - 2)
    i = pos.astype("i")
    out = y[i] + (y[i + 1] - y[i]) * (pos - i)
    env = 0.5 - 0.5 * np.cos(
        np.pi * np.clip(np.minimum(t / att, (t[-1] - t) / rel), 0, 1)
    )
    if k in long:
        env *= 0.7 + 0.3 * np.sin(np.pi * t / t[-1]) ** 2
    return (
        filt((out * env).astype("f"), cut * (0.75 + v / 286))
        * 10 ** (db / 20)
        * (v / 64) ** 1.43
    )


def room(rng, rt):
    t = np.arange(int(rt * S)) / S
    x = rng.normal(size=len(t)) * np.exp(-7 * t / rt) * np.minimum(1, t / 0.085) ** 2
    x = filt(filt(x, 5030), 145, "highpass")
    x /= np.linalg.norm(x)
    for lag, gain in ((0.021, 0.24), (0.037, 0.21), (0.059, -0.17), (0.088, 0.13)):
        x[int(S * lag * rng.uniform(0.91, 1.10))] += gain
    return x


def add(dst, at, x):
    at %= len(dst)
    count = min(len(dst) - at, len(x))
    dst[at : at + count] += x[:count]
    if count < len(x):
        dst[: len(x) - count] += x[count:]


class Score:
    def __init__(self, id, title, metre, seconds, form, groups, rt=2.5):
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*[DNTF]", id):
            raise ValueError(f"Expected a cue ID ending in D, N, T or F: {id}")
        if metre not in (6, 8):
            raise ValueError("Only 6/8 and 4/4 are supported")
        self.id, self.title, self.b, self.sec, self.rt = id, title, metre, seconds, rt
        self.form = form.split()
        self.bars = len(self.form)
        self.rng = np.random.default_rng(
            sum(ord(c) * (i + 1) for i, c in enumerate(id))
        )
        self.events = defaultdict(list)
        self.groups = groups

        self.gain = {}
        self.size = round(seconds * S)
        self.scale = np.array(
            [
                1
                + 0.011 * np.sin(j * 1.23)
                + 0.006 * np.sin(j * 0.47)
                + (0.055 if j + 2 in groups else 0.017 if j % 4 == 3 else 0)
                for j in range(self.bars)
            ]
        )
        self.scale *= seconds / self.scale.sum()
        self.ts = np.r_[0, np.cumsum(self.scale)]

    def at(self, x):
        return float(np.interp(x / self.b, np.arange(self.bars + 1), self.ts))

    def note(self, k, m, b, n, d, v):
        start = (m - 1) * self.b + b
        if (
            k not in cfg
            or not 1 <= m <= self.bars
            or not 0 <= b < self.b
            or not 0 < v < 125
            or d <= 0
        ):
            raise ValueError(f"{self.id}: invalid note {k} {m=} {b=} {n=} {d=} {v=}")
        self.events[k].append(
            (start, key(n), min(d, self.bars * self.b - start), int(v))
        )

    def melody(self, k, start, line, vol=63, shift=0):
        for num, bar in enumerate(line.strip().split("|"), start):
            if not 1 <= num <= self.bars:
                raise ValueError(f"{self.id}: bar {num} outside the score")
            if bar.strip() == "-":
                continue
            t = 0
            for cell in bar.split():
                name, ds, *dv = cell.split(":")
                d = float(ds)
                if d <= 0 or len(dv) > 1:
                    raise ValueError(f"{self.id} bar {num}: invalid cell {cell}")
                if name != "_":
                    for nn in name.split("/"):
                        self.note(
                            k,
                            num,
                            t,
                            key(nn) + shift,
                            max(0.04, d - (0.07 if d > 1 else 0.043)),
                            vol + (int(dv[0]) if dv else 0),
                        )
                t += d
            if abs(t - self.b) >= 0.0001:
                raise ValueError(
                    f"{self.id} bar {num}: expected {self.b} eighths, got {t} in {bar}"
                )

    def render(self, work, wav_dir=None):
        """Write MIDI to work, plus a master and timing sheet for audio renders."""
        if wav_dir:
            if not bank:
                raise ValueError(
                    "Load a verified instrument bank before rendering audio"
                )
            mix = np.zeros((self.size, 2), "f")
            send = np.zeros(self.size, "f")
        mid = mido.MidiFile(ticks_per_beat=2 * T)
        meta = mid.add_track(name=self.title)
        meta.append(
            mido.MetaMessage(
                "time_signature",
                numerator=self.b // 2 if self.b != 6 else 6,
                denominator=4 if self.b != 6 else 8,
            )
        )
        for m, secs in enumerate(self.scale, 1):
            meta.append(
                mido.MetaMessage(
                    "set_tempo",
                    tempo=round(2e6 * secs / self.b),
                    time=self.b * T if m != 1 else 0,
                )
            )
            if m in self.groups:
                meta.append(mido.MetaMessage("marker", text=self.groups[m]))
        meta.append(mido.MetaMessage("end_of_track", time=self.b * T))
        channel = iter([i for i in range(16) if i != 9])
        for k, events in self.events.items():
            tr = mid.add_track(name=k)
            prog, pan, wet = cfg[k][:3]
            ch = 9 if k in drums else next(channel)
            if ch != 9:
                tr.append(mido.Message("program_change", channel=ch, program=prog))
                tr.append(
                    mido.Message(
                        "control_change",
                        channel=ch,
                        control=10,
                        value=round(64 + pan * 63),
                    )
                )
            if wav_dir:
                stem = np.zeros_like(send)
            data = []
            lastoff = {}
            for j, (b, n, d, v) in enumerate(sorted(events)):
                delay = (
                    np.clip(self.rng.normal(0.004, 0.009), -0.017, 0.022)
                    if b > 0.03
                    else 0.0
                )
                t = self.at(b) + delay
                dt = max(0.03, self.at(b + d) - t)
                midi_p = prog if ch == 9 else n
                tick = round(b * T)
                end = min(
                    self.bars * self.b * T, tick + (110 if ch == 9 else round(T * d))
                )
                if midi_p in lastoff and lastoff[midi_p][0] > tick:
                    lastoff[midi_p][0] = tick
                lastoff[midi_p] = [end, midi_p, 0]
                data.extend([[tick, midi_p, v], lastoff[midi_p]])
                if not wav_dir:
                    continue
                x = draw(k, n, dt, v, self.rng, j)
                add(stem, round(t * S), x)
            last = 0
            for tick, n, v in sorted(data):
                tr.append(
                    mido.Message(
                        "note_on" if v else "note_off",
                        channel=ch,
                        note=n,
                        velocity=v,
                        time=tick - last,
                    )
                )
                last = tick
            tr.append(
                mido.MetaMessage("end_of_track", time=self.bars * self.b * T - last)
            )
            if not wav_dir:
                continue
            stem *= 10 ** (self.gain.get(k, 0) / 20)
            pan = (1 + pan) * np.pi / 4
            mix[:, 0] += stem * np.cos(pan)
            mix[:, 1] += stem * np.sin(pan)
            send += stem * wet
        mid.save(work / (self.id + ".mid"))
        print(
            self.id,
            self.title,
            "bars",
            self.bars,
            "tempo",
            round(30 * self.b * self.bars / self.sec, 1),
            "notes",
            sum(map(len, self.events.values())),
            flush=True,
        )
        if not wav_dir:
            return
        for side in range(2):
            tail = signal.oaconvolve(send, room(self.rng, self.rt))
            mix[:, side] += 0.78 * tail[: self.size]
            add(mix[:, side], 0, 0.78 * tail[self.size :])
        mix = filt(np.concatenate([mix[-S:], mix]), 33, "highpass")[S:]
        meter = LU.Meter(S)
        target = {"T": -21.8, "F": -18.5, "N": -20.4, "D": -19.3}[self.id[-1]]
        mix *= 10 ** ((target - meter.integrated_loudness(mix)) / 20)
        mix = np.tanh(mix * 0.91) / 0.91
        mix *= min(1, 0.82 / np.max(abs(mix)))
        if not np.isfinite(mix).all():
            raise ValueError(f"{self.id}: non-finite mix")
        dest = wav_dir / (self.id + ".wav")
        sf.write(dest, mix, S, subtype="PCM_16")
        print(
            "level",
            round(meter.integrated_loudness(mix), 2),
            "peak",
            round(20 * np.log10(abs(mix).max()), 2),
        )
        info = {
            "name": self.title,
            "duration": self.sec,
            "bars": self.bars,
            "beats": self.b,
            "sections": self.groups,
            "barMs": np.rint(self.ts * 1000).astype(int).tolist(),
            "parts": {k: len(e) for k, e in self.events.items()},
        }
        (work / (self.id + ".json")).write_text(json.dumps(info, indent=2) + "\n")
