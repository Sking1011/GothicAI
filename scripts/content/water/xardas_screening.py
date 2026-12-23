"""Verify Xardas clips and screen synchronized takes without solver labels."""
import argparse
import json
from pathlib import Path
import secrets
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFont


SHOTS = dict(wide=240,side=90,crest=90,macro=90,behind=90,through=135,
             impact=90,dive=240,night=90,swimmer=150,barrel=150,probe=150)


def verify(path,frames,width,height):
    command = ['ffprobe','-v','error','-select_streams','v:0','-show_entries',
               'stream=width,height,avg_frame_rate:frame=best_effort_timestamp_time',
               '-of','json',str(path)]
    data = json.loads(subprocess.check_output(command))
    video, = data['streams']
    if (video['width'],video['height'],video['avg_frame_rate'])!=(width,height,'30/1'):
        raise ValueError(f'Unexpected format {path}: {video}')
    pts = np.array([float(i['best_effort_timestamp_time']) for i in data['frames']])
    if len(pts)!=frames or np.max(abs(pts-np.arange(frames)/30))>.0001:
        raise ValueError(f'Invalid timeline {path}')
    command = ['ffmpeg','-v','error','-xerror','-i',str(path),'-vf','scale=160:120',
               '-pix_fmt','gray','-f','rawvideo','-']
    raw = subprocess.check_output(command)
    gray = np.frombuffer(raw,'u1').reshape(frames,-1).astype('f')
    change = np.abs(np.diff(gray,axis=0)).mean(1)
    if change.min()==0:
        raise ValueError(f'Frozen frames in {path} at {change.argmin()}')
    return dict(frames=frames,min_change=float(change.min()),max_change=float(change.max()),
                peak_at=int(change.argmax()+1),luma=gray.mean(1).tolist())


def screen(out,paths,shot):
    if not 2<=len(paths)<=6 or len(set(paths))!=len(paths):
        raise ValueError('Provide two to six distinct clips')
    out.parent.mkdir(exist_ok=True,parents=True)
    key = out.with_suffix('.json')
    if key.exists():
        order = list(map(Path,json.loads(key.read_text())['order']))
        if sorted(order)!=sorted(paths):
            raise ValueError('The comparison already has different sources')
    else:
        order = paths.copy()
        secrets.SystemRandom().shuffle(order)
    width = 1600 if shot else 640
    frames = SHOTS[shot] if shot else (150 if paths[0].parent.name.endswith(
        ('-impact','-pool','-body')) else 90)
    audit = [verify(path,frames,width,width*3//4) for path in order]
    key.write_text(json.dumps(dict(order=list(map(str,order)),audit=audit),indent=2))
    # Crop the cut ends of the local test cube equally for all sheet views.
    crop = 'crop=480:360,' if not shot and frames==90 else ''
    cols = 2 if len(order) in (2,4) else 3
    rows = (len(order)+cols-1)//cols
    w = 800 if shot else 480
    h = w*3//4
    overlay = Image.new('RGBA',(cols*w,rows*h))
    draw = ImageDraw.Draw(overlay)
    font = ImageFont.load_default(size=24)
    inputs,filters,layout = [],[],[]
    for i,path in enumerate(order):
        x,y = i%cols*w,i//cols*h
        layout.append(f'{x}_{y}')
        draw.rounded_rectangle((x+12,y+12,x+54,y+54),7,'#102233e0')
        draw.text((x+33,y+33),chr(65+i),fill='white',font=font,anchor='mm')
        inputs.extend(['-i',str(path)])
        filters.append(f'[{i}:v]{crop}scale={w}:{h},setsar=1[v{i}]')
    if len(order)<cols*rows:
        draw.rectangle((w*(cols-1),h*(rows-1),w*cols,h*rows),fill='#102233')
    overlay.save(out.with_suffix('.png'))
    sources = ''.join(f'[v{i}]' for i in range(len(order)))
    filters.append(f'{sources}xstack=inputs={len(order)}:layout={"|".join(layout)}:fill=black[stack]')
    filters.append(f'[stack][{len(order)}:v]overlay=repeatlast=1')
    subprocess.run(['ffmpeg','-v','error','-xerror','-y',*inputs,'-i',str(out.with_suffix('.png')),
                    '-filter_complex',';'.join(filters),'-an','-vcodec','libx264','-preset','fast',
                    '-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',str(out)],check=True)
    verify(out,frames,w*cols,h*rows)
    print(out,frames,flush=True)


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('out',type=Path)
    parser.add_argument('paths',nargs='+',type=Path)
    parser.add_argument('--shot',choices=SHOTS)
    screen(**vars(parser.parse_args()))
