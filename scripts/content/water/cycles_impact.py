"""Measure the downward water flux of paired Xardas particle runs in SI units."""
import json
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from cycles_surface import particles_from


HEIGHTS = (1.95, 1.18, .38)
# Fixed sampling windows independent of solver resolution.
BINS = (np.linspace(-2.7, 2.7, 28), np.linspace(-10.5, -3.3, 37))


def measure(run, center, frames=None):
    meta = json.loads((run/'cache/stflip_meta.json').read_text())
    fps = meta['settings']['fps']
    volume = meta['dx']**3/meta['settings']['particles_per_cell']
    if frames is None:
        frames = int(meta['frame_end_baked'])
    maps = np.zeros((frames, len(HEIGHTS), 27, 36))
    splash = np.zeros(frames)
    tagged = np.zeros((frames, len(HEIGHTS)+1))
    for i in range(frames):
        with np.load(run/'cache'/f'stflip_{i+1:06}.npz') as raw:
            p, v = particles_from(raw), raw['velocities'].astype(np.float32)
            tracked = raw['tracked'] if 'tracked' in raw else None
        if meta.get('parcels','contact' in meta):
            with np.load(run/f'parcels_{i+1:06}.npz') as raw:
                p = np.vstack([p,raw['pos']])
                v = np.vstack([v,raw['vel']])
        x, y, z = p.T
        vz = v[:, 2]
        near = (abs(x-center)<2.7) & (y>-10.5) & (y<-3.3)
        splash[i] = volume*vz[near & (abs(z-.38)<.19) & (vz>2)].sum()/.38
        active = near & (vz<-8)
        if tracked is not None:
            tagged[i,0] = len(tracked)*volume
            fast = tracked[active[tracked]]
            for j,h in enumerate(HEIGHTS):
                tagged[i,j+1] = -volume*vz[fast[abs(z[fast]-h)<.19]].sum()/.38
        x, y, z, speed = x[active]-center, y[active], z[active], -vz[active]
        for j, height in enumerate(HEIGHTS):
            mask = abs(z-height)<.19
            maps[i, j] = np.histogram2d(x[mask], y[mask], bins=BINS,
                                        weights=speed[mask]*volume/.38)[0]
    return fps, maps, splash, tagged


def moments(maps):
    x, y = np.meshgrid(*[(e[:-1]+e[1:])*.5 for e in BINS], indexing='ij')
    total = maps.sum((-1,-2))
    weight = maps/np.maximum(total[...,None,None], 1e-12)
    def mean(value):
        return (weight*value).sum((-1,-2))
    cx, cy = mean(x), mean(y)
    width = np.sqrt(np.maximum(mean(x*x+y*y)-cx*cx-cy*cy, 0))
    return np.stack((total, cx, cy, width), axis=-1)


def paired(body, control, arm, output):
    center = {'barrel':1.45, 'swimmer':-5.3}[arm]
    a, b = [json.loads((d/'cache/stflip_meta.json').read_text()) for d in (body, control)]
    frames = None
    start = 40
    if 'contact' in a:
        if (b.get('mode')!='both' or a['mode'] not in (arm,'probe')
                or (a['mode']=='probe' and arm!='barrel')
                or a.get('solver')!=b.get('solver')
                or any(a[k]!=b[k] for k in ('contact','settings','sources'))
                or a.get('outlet')!=b.get('outlet')
                or (body/'bed.npz').read_bytes()!=(control/'bed.npz').read_bytes()):
            raise ValueError('Expected paired full-height domains and the same bed')
        start = a['contact']
        frames = a['frame_end_baked']
        if frames>b['frame_end_baked']:
            raise ValueError('Incomplete control')
    else:
        source, dry = [json.loads((d/'inlet.json').read_text()) for d in (body, control)]
        if (source['arm'] != arm or dry['mode'] != 'control'
                or source['mode'] not in ('contact', 'probe')
                or any(source[k] != dry[k] for k in ('arm', 'height_m', 'strips', 'rate'))):
            raise ValueError('The runs require the same arm, inlet and sample times')
    if any(a[k] != b[k] for k in ('dx', 'origin', 'dims')):
        raise ValueError('Body and control require the same domain and spacing')
    fps, actual, splash, tagged = measure(body, center, frames)
    hz, reference, baseline, _ = measure(control, center, frames)
    if fps != hz or actual.shape != reference.shape:
        raise ValueError('Compare the same sampling rate and time window')
    if len(actual) <= ((start-1)/30+.5)*fps:
        raise ValueError('Missing pre-entry interval after warm-up')
    t = np.arange(len(actual))/fps-(start-1)/30
    difference = .5*np.abs(actual-reference).sum((-1,-2))
    delta = moments(actual)-moments(reference)
    entry = .5
    if tagged[:,0].any():
        # Tagging uses the state immediately before the recorded time step.
        entry = t[np.flatnonzero(tagged[:,0])[0]]-1/fps
        if entry<=0:
            raise ValueError('Missing pre-contact background for the suspended cask')
        print('First marker within 18 cm of the probe at',entry)
    threshold = difference[(t>=0)&(t<entry)].max(0)
    if 'contact' in a:
        # A bit-level velocity difference can cross a zero background.
        # Resolve at least one nominal marker crossing a sample slab.
        speed = np.sqrt(2*9.81*(23.-np.array(HEIGHTS)))
        quantum = a['dx']**3/a['settings']['particles_per_cell']
        threshold = np.maximum(threshold,quantum*speed/.38)
    np.savez_compressed(output, time=t, heights=HEIGHTS, flux=actual, control=reference,
                        delta=delta, redistributed=difference, upward=splash-baseline,
                        threshold=threshold, tagged=tagged, entry=entry)
    if (body/'probe.jsonl').exists():
        # Require three consecutive samples above pre-entry noise.
        for j, height in enumerate(HEIGHTS):
            above = difference[:,j]>threshold[j]
            if tagged[:,0].any():
                above &= tagged[:,j+1]>0
            detected = np.flatnonzero((t[:-2]>=entry) & above[:-2] & above[1:-1] & above[2:])
            print('Height', height, 'onset_s', t[detected[0]] if len(detected) else None,
                  'threshold_m3_s', threshold[j], 'peak_m3_s', difference[:,j].max())


if __name__ == '__main__':
    body, control, arm, output = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
    paired(Path(body), Path(control), arm, Path(output))
