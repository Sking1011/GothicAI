"""Stereo one-shot performance for First Glint. All timing follows the score."""

import argparse
import hashlib
import json
from functools import lru_cache
from pathlib import Path

import mido
import numpy as np
import pyloudnorm as lu
import soundfile as sf
from ensemble import key
from scipy import signal

rate = 48000
ticks = 960
# General MIDI program or drum key, trim in dB, pan, hall send, attack and release.
parts = {
    "bass": (43, -2.1, 0.03, 0.19, 0.146, 0.36),
    "bow": (42, -8.1, 0.26, 0.38, 0.187, 0.33),
    "viola": (41, -6.8, 0.15, 0.46, 0.165, 0.29),
    "vlnf": (40, -6.9, -0.37, 0.60, 0.23, 0.34),
    "horn": (60, -4.4, -0.17, 0.57, 0.132, 0.29),
    "choir": (52, -1.7, 0.02, 0.69, 0.32, 0.49),
    "harp": (46, -1.6, -0.29, 0.43, 0.001, 0.45),
    "kettles": (47, 1.3, 0.09, 0.38, 0.001, 0.48),
    "drum": (36, 9.1, 0, 0.33, 0.001, 0.63),
    "hide": (41, 3.8, -0.09, 0.39, 0.001, 0.23),
    "hand": (62, 0.6, 0.32, 0.42, 0.001, 0.13),
    "iron": (56, -10.6, 0.35, 0.85, 0.0005, 0.47),
    "sand": (82, -21.5, -0.23, 0.41, 0.002, 0.2),
    "air": (55, -11.6, 0.29, 0.69, 0.004, 0.54),
    "gong": (52, -4.9, -0.18, 0.74, 0.02, 0.48),
    "crash": (49, -8.5, 0.29, 0.76, 0.001, 0.64),
    "breath": (73, -10.8, -0.25, 0.78, 0.038, 0.19),
}
pitched = ["bass", "bow", "viola", "vlnf", "horn", "choir", "harp", "kettles"]


def amp(db):
    return 10 ** (db / 20)


def rms(x):
    return np.sqrt(np.mean(x.astype(float) ** 2))


def filter_audio(x, hz, kind="lowpass", order=2):
    return signal.sosfilt(signal.butter(order, hz, fs=rate, btype=kind, output="sos"), x, axis=0).astype(
        "float32"
    )


def ease(x):
    return 0.5 - 0.5 * np.cos(np.clip(x, 0, 1) * np.pi)


def band(x, center, width):
    b, a = signal.iirpeak(center, center / width, fs=rate)
    return signal.lfilter(b, a, x)


def room(seed, decay):
    rng = np.random.default_rng(seed)
    t = np.arange(round(decay * rate)) / rate
    y = rng.normal(size=len(t)) * np.exp(-6.9 * t / decay) * ease(t / 0.082)
    y = filter_audio(filter_audio(y, 4900), 125, "highpass")
    y /= np.linalg.norm(y)
    for lag, gain in ((0.023, 0.26), (0.038, -0.18), (0.063, 0.22), (0.079, -0.15), (0.105, 0.16)):
        y[round(lag * rate * rng.uniform(0.91, 1.08))] += gain
    return y


def choir(n, t, rng):
    # Independent glottal pulses, vibrato and slow vowel opening for each singer.
    stereo = np.zeros((len(t), 2), dtype=np.float32)
    for j in range(7):
        form = rng.uniform(0.942, 1.08) * (1.12 if n > 56 else 1)
        vibrato = np.sin(2 * np.pi * t * rng.uniform(4.44, 5.71) + rng.uniform(0, 6.28))
        cents = (-12 + 4 * j) + rng.uniform(-1.7, 1.7) + vibrato * rng.uniform(5, 15) * ease(t / 0.48)
        cents += 6 * np.sin(t * rng.uniform(1, 3) + j * 1.6) - rng.uniform(9, 43) * np.exp(-t * 14)
        f = 440 * 2 ** ((n - 69 + cents / 100) / 12)
        phase = np.remainder(rng.random() + np.cumsum(f / rate), 1)
        pulse = np.sin(np.minimum(phase / 0.63, 1) * np.pi) ** 2
        src = np.diff(pulse, prepend=pulse[0])
        air = filter_audio(rng.normal(size=len(t)), 1400, "highpass")
        src += air * (0.00068 + (0.004 if n > 56 else 0.0022) * np.exp(-t * 7))
        o = band(src, 413 * form, 95) + 0.52 * band(src, 825 * form, 110)
        a = band(src, 692 * form, 115) + 0.65 * band(src, 1150 * form, 147)
        top = band(src, 2530 * form, 210) + 0.48 * band(src, 3260 * form, 240)
        vowel = 0.16 + 0.72 * ease((t - rng.uniform(0.07, 0.38)) / min(1.37, 0.56 * t[-1])) * ease(
            (t[-1] - t) / 0.77
        )
        tone = o * (1 - vowel) + a * vowel + 0.34 * top
        tone *= ease((t - rng.uniform(0, 0.09)) / 0.2) * (0.95 + 0.05 * np.cos(t * 3 + j))
        tone /= rms(tone)
        pan = (0.12 + 0.76 * ((3 * j) % 7) / 6) * np.pi / 2
        stereo[:, 0] += tone * np.cos(pan)
        stereo[:, 1] += tone * np.sin(pan)
    return stereo / rms(stereo)


def airsound(t, rng):
    z = rng.normal(size=len(t))
    return band(z, 620, 300) + 0.76 * band(z, 1590, 480) + 0.34 * band(z, 2900, 860)


def bank_index(root):
    bank = {}
    source = Path(__file__).parent
    core = (source / "instruments.tsv").read_text().splitlines()
    extra = (source / "start-instruments.tsv").read_text().splitlines()
    for line in [
        line for line in core if line.split("_")[0] in ("horn", "bow", "bass", "viola", "harp", "skin", "tap")
    ] + extra:
        name, digest, _ = line.split("\t")
        path = root / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Bad sample: {name}")
        label, pitch = path.stem.split("_")
        num = int(pitch) if pitch.isdigit() else key(pitch) + 12
        bank.setdefault(label, {})[num] = path
    return bank


@lru_cache(None)
def source(path):
    x, r = sf.read(path, dtype="float32", always_2d=True)
    x = x.mean(axis=1)
    if r != rate:
        x = signal.resample_poly(x, rate, r)
    x = filter_audio(x, 27, "highpass")
    onset = max(0, np.argmax(abs(x) > 0.036 * abs(x).max()) - 125)
    if path.name.startswith(("viola", "bow")):
        onset += int(0.107 * rate)
    return x[onset:]


def voice(k, n, v, d, rng, j, bank):
    _, trim, pan, send, att, rel = parts[k]
    t = np.arange(round((d + rel) * rate)) / rate
    if k == "choir":
        x = choir(n, t, rng)
        trim += np.clip((n - 53) * 0.21, -1.5, 2.1)
    elif k == "breath":
        x = filter_audio(airsound(t, rng), 2450 if j % 2 == 0 else 1580)
        x /= rms(x)
        x *= 0.3 + 0.7 * ease(t / 0.143) * ease((d - t) / 0.296)
    else:
        lib = {"drum": "gran", "hide": "skin", "hand": "tap", "crash": "cym", "air": "swell"}.get(k, k)
        if k == "kettles":
            freq = 440 * 2 ** ((n - 69) / 12)
            idx = min([1, 2, 3], key=lambda i: abs(freq - [0, 91, 121, 142][i]))
            ratio = freq / [0, 91, 121, 142][idx]
        elif k in pitched:
            idx = min(bank[lib], key=lambda a: abs(a - n))
            ratio = 2 ** ((n - idx + rng.normal(0, 0.015)) / 12)
        else:
            idx = 1 + j % len(bank[lib])
            ratio = {
                "drum": 0.76,
                "hide": 0.897,
                "hand": 0.955,
                "iron": 0.49,
                "gong": 1.045,
                "air": 1.09,
                "sand": 0.917,
                "crash": 0.86,
            }[k] * rng.uniform(0.974, 1.026)
            if k == "hide":
                ratio *= 1 if j % 3 else 0.832
            if k == "sand":
                ratio *= rng.uniform(0.97, 1.38)
            if k == "iron":
                ratio *= 1 if j % 2 else 0.75
        raw = source(bank[lib][idx])
        if k == "air":
            raw = raw[int(0.96 * rate) :]
        t = t[: int((len(raw) - 2) / ratio)]
        x = np.interp(t * rate * ratio, np.arange(len(raw)), raw)
        cutoff = {
            "horn": 3550,
            "bow": 4000,
            "bass": 1640,
            "viola": 4800,
            "vlnf": 5950,
            "iron": 6050,
            "hide": 5100,
            "harp": 7690,
            "hand": 5270,
            "kettles": 2670,
            "drum": 2450,
        }.get(k, 9700)
        x = filter_audio(x, cutoff * (0.80 + v / 345))
        sustained = k in ("bass", "viola", "bow", "horn", "vlnf")
        normal = 1.96 if sustained else 0.62 if k in ("gong", "sand", "air") else 0.156
        x /= max(rms(x[: round(rate * normal)]), 1.0e-7)
        if k == "drum":
            # A second resonant skin bends down to the low D.
            x *= 0.81
            x += 1.01 * np.exp(-2.77 * t) * np.sin(2 * np.pi * (44.2 * t + 0.9 * (1 - np.exp(-24 * t))))
            x += 0.47 * np.exp(-1.64 * t) * np.sin(2 * np.pi * (36.71 * t + 0.34 * (1 - np.exp(-12 * t))))
        if sustained:
            x *= 0.72 + 0.35 * np.sin(np.pi * t / t[-1]) ** 2
    env = ease(t / min(d * 0.3, att)) * ease((t[-1] - t) / min(rel, d * 0.67))
    env *= amp(trim) * (v / 70) ** 1.62
    mono = x.ndim == 1
    if mono:
        angle = np.pi / 4 * (1 + pan + rng.uniform(-0.041, 0.041))
        x = (env * x)[:, None] * np.array([np.cos(angle), np.sin(angle)])
    else:
        x = x * env[:, None] / np.sqrt(2)
    return x.astype("float32"), send


def produce(label, tempo, marks, score, out, bank):
    rng = np.random.default_rng(1285)
    times = np.cumsum([0] + tempo)

    def at(beat):
        return np.interp(beat / 4, np.arange(len(times)), times)

    length = round(times[-1] * rate)
    mid = mido.MidiFile(ticks_per_beat=ticks)
    conductor = mid.add_track(name="First Glint")
    conductor.append(mido.MetaMessage("time_signature", numerator=4, denominator=4))
    for j, seconds in enumerate(tempo):
        conductor.append(
            mido.MetaMessage("set_tempo", tempo=round(seconds * 250000), time=0 if not j else 4 * ticks)
        )
        if j + 1 in marks:
            conductor.append(mido.MetaMessage("marker", text=marks[j + 1]))
    conductor.append(mido.MetaMessage("end_of_track", time=4 * ticks))
    count = 0
    bus = np.zeros((length, 2), dtype="float32")
    wet = np.zeros(length, dtype="float32")
    for k, (prog, *_) in parts.items():
        events = sorted([row[1:] for row in score if row[0] == k])
        if not events:
            continue
        track = mid.add_track(name=k)
        channel = pitched.index(k) if k in pitched else 9
        if channel != 9:
            track.append(mido.Message("program_change", channel=channel, program=prog))
            track.append(
                mido.Message(
                    "control_change", channel=channel, control=10, value=round(64 + parts[k][2] * 63)
                )
            )
        data = []
        last = {}
        for j, (b, t, n, d, v) in enumerate(events):
            start = 4 * (b - 1) + t
            if not (0 <= start < start + d <= len(tempo) * 4 and 0 < v < 128):
                raise ValueError((k, b, t, n, d, v))
            pitch = key(n) if k in pitched else prog
            tick = round(start * ticks)
            if pitch in last:
                last[pitch][0] = min(tick, last[pitch][0])
            last[pitch] = [round((start + d) * ticks), pitch, 0]
            data.extend([[tick, pitch, v], last[pitch]])
            count += 1
            off = 0 if k == "drum" else rng.normal(0.001, 0.012 if k in pitched else 0.006)
            if k == "breath":
                off -= 0.04
            if k == "air":
                off -= 0.25
            tm = max(0.038, at(start) + off + 0.038)
            idx = round(tm * rate)
            x, send = voice(k, pitch, v, max(0.071, at(start + d) + 0.038 - tm), rng, j, bank)
            x = x[: length - idx]
            bus[idx : idx + len(x)] += x
            wet[idx : idx + len(x)] += x.mean(axis=1) * send
        last_tick = 0
        for tick, pitch, v in sorted(data):
            track.append(
                mido.Message(
                    "note_on" if v else "note_off",
                    note=pitch,
                    channel=channel,
                    velocity=v,
                    time=tick - last_tick,
                )
            )
            last_tick = tick
        track.append(mido.MetaMessage("end_of_track", time=len(tempo) * 4 * ticks - last_tick))
    if count != len(score):
        raise ValueError("Unassigned instrument")
    mid.save(out / (label + ".mid"))
    for side in range(2):
        bus[:, side] += (
            0.94 * signal.oaconvolve(wet, room(501 + side, 3.8 if length > rate * 10 else 2.45))[:length]
        )
    bus = filter_audio(bus, 24, "highpass")
    low = signal.sosfiltfilt(signal.butter(3, 78, fs=rate, output="sos"), bus, axis=0)
    bus += 0.61 * low
    body = signal.sosfiltfilt(
        signal.butter(2, [182, 440], btype="bandpass", fs=rate, output="sos"), bus, axis=0
    )
    bus -= 0.29 * body
    edge = signal.sosfiltfilt(
        signal.butter(2, [720, 1900], btype="bandpass", fs=rate, output="sos"), bus, axis=0
    )
    bus += 0.32 * edge
    tail = round((2.04 if length > rate * 10 else 1.18) * rate)
    bus[-tail:] *= ease(np.linspace(1.0, 0.0, tail))[:, None]
    meter = lu.Meter(rate)
    bus *= amp(-16.45 - meter.integrated_loudness(bus))
    bus = np.tanh(bus * 0.77) / 0.77
    peak = max(abs(signal.resample_poly(a, 4, 1, axis=0)).max() for a in np.array_split(bus, 8))
    bus *= min(1, 0.876 / peak)
    print(
        label,
        count,
        round(mid.length, 5),
        "LUFS",
        round(meter.integrated_loudness(bus), 2),
        "dBTP",
        round(20 * np.log10(min(0.876, peak)), 2),
        flush=True,
    )
    sf.write(out / (label + ".wav"), bus, rate, subtype="PCM_16")
    (out / (label + ".json")).write_text(
        json.dumps({"bars": times.tolist(), "parts": score, "sections": marks}, indent=1) + "\n"
    )


def perform(cues):
    parser = argparse.ArgumentParser(description="Render both versions of First Glint.")
    parser.add_argument("bank", type=Path, help="Local directory of verified WAV samples")
    parser.add_argument("out", type=Path, help="New take directory")
    args = parser.parse_args()
    bank = bank_index(args.bank)
    args.out.mkdir()
    for label, tempo, marks, score in cues:
        produce(label, tempo, marks, score, args.out, bank)
