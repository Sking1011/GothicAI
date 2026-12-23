"""Extract SI boundary data once for all Xardas comparison runs."""
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

# Each 4.8 m window starts at the stated horizontal cross section.
# Local (x, y, z) follows world (-Z, X, -Y). 24 frames of pre-roll.
CASES = dict(crest=(2.25,-2.75,21.,1), sheet=(-5.3,-5.45,12.,2),
             impact=(1.45,-6.8,2.7,1))
LENGTH = 4.8
START = 90


def extract(run, out):
    meta = json.loads((run/'cache/stflip_meta.json').read_text())
    vol = meta['dx']**3/meta['settings']['particles_per_cell']
    out.mkdir(parents=True,exist_ok=False)
    sources = {i: [int(k) for k,v in meta['sources'].items() if v==i] for i in (1,2)}
    series = {case: [] for case in CASES}
    for i in range(174):
        with np.load(run/'cache'/f'stflip_{i+START:06}.npz') as raw:
            pos = raw['positions_mm'].astype('f')*.001
            keep = (pos[:,2]>2.39)&(raw['velocities'][:,2]<-3)
            p = pos[keep]
            v = raw['velocities'][keep].astype('f')
            source = raw['source'][keep]
        for case,(x,y,z,arm) in CASES.items():
            if i>=114 and case!='impact':
                continue
            mask = (abs(p[:,2]-z)<.3)&(abs(p[:,1]-y)<2.35)&np.isin(source,sources[arm])
            # Use eight fixed 30 cm strips, preserving discharge by varying
            # strip depth. Keep the same physical aperture across grid levels.
            sections = []
            for j in range(8):
                select = mask&(abs(p[:,0]-x-(j-3.5)*.3)<.15)
                if not select.any():
                    sections.append([0.,0.,0.,0.,0.])
                    continue
                width = vol*select.sum()/(.3*.6)
                mid = np.clip(LENGTH/2+y-np.median(p[select,1]),width/2,LENGTH-width/2)
                a,b,c = v[select].mean(axis=0)
                sections.append([mid-width/2,mid+width/2,-c,a,-b])
            series[case].append(sections)
    for case,data in series.items():
        data = np.asarray(data,'<f8')
        if data[:,:,0].min()<0 or data[:,:,1].max()>LENGTH:
            raise ValueError(f'{case} exceeds the aperture')
        path = out/(case+'.bin')
        data.tofile(path)
        q = ((data[:,:,1]-data[:,:,0])*data[:,:,2]*.3).sum(1)
        print(case,data.shape, q.mean(), q.std(),hashlib.sha256(path.read_bytes()).hexdigest())
    (out/'source.json').write_text(json.dumps(dict(cache=meta['cache_owner_id'],
        start=START,fps=30,pre_roll=24,windows=CASES),indent=2))


if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--')+1:]
    extract(*map(Path,args))
