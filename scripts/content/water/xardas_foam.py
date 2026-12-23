"""Generate an atomizationFoam v2212 window from the shared Xardas inlets."""
import re
import shutil
import struct
import sys
from pathlib import Path


def replace(path,key,value):
    text,n = re.subn(r'(?m)^\s*'+key+r'\s+[^;]+;',f'\n{key} {value};',path.read_text())
    if n!=1:
        raise ValueError(f'Unexpected {path}: {key}')
    path.write_text(text)


def values(seq):
    return f'{len(seq)}\n(\n'+'\n'.join(seq)+'\n)\n'


def vector(row):
    return '('+' '.join(f'{v:.8g}' for v in row)+')'


def write_case(root,scene,n,steps,count):
    base = next(Path('bulk').glob('atomizationFoam-*/run/crossFlow'))
    root.mkdir()
    for folder in ('0','constant','system'):
        shutil.copytree(base/folder,root/folder,ignore=shutil.ignore_patterns('triSurface'))
    system = root/'system'
    props = root/'constant'
    path = system/'blockMeshDict'
    path.write_text(path.read_text().split('}',1)[0]+"""}
scale 1;
vertices ((0 0 0)(4.8 0 0)(4.8 4.8 0)(0 4.8 0)
          (0 0 4.8)(4.8 0 4.8)(4.8 4.8 4.8)(0 4.8 4.8));
blocks (hex (0 1 2 3 4 5 6 7) (N N N) simpleGrading (1 1 1));
boundary
(
 INLET_LIQUID { type patch; faces ((0 4 7 3)); }
 OUTLET { type patch; faces ((1 2 6 5)); }
 WALL { type wall; faces ((0 1 5 4)(3 7 6 2)(0 3 2 1)(4 5 6 7)); }
);
""".replace('(N N N)',f'({n} {n} {n})'))
    if scene=='impact':
        # Two blocks, in order from the falling jet to the pool floor.
        # Leave the sides of the upper block open for overflow.
        a = n*9//16
        path.write_text(path.read_text().split('vertices')[0]+f"""
vertices ((0 0 0)(2.7 0 0)(2.7 4.8 0)(0 4.8 0)
          (0 0 4.8)(2.7 0 4.8)(2.7 4.8 4.8)(0 4.8 4.8)
          (4.8 0 0)(4.8 4.8 0)(4.8 0 4.8)(4.8 4.8 4.8));
blocks (
 hex (0 1 2 3 4 5 6 7) ({a} {n} {n}) simpleGrading (1 1 1)
 hex (1 8 9 2 5 10 11 6) ({n-a} {n} {n}) simpleGrading (1 1 1)
);
boundary
(
 INLET_LIQUID {{ type patch; faces ((0 4 7 3)); }}
 OUTLET {{ type patch; faces ((0 1 5 4)(3 7 6 2)); }}
 WALL {{ type wall; faces ((0 3 2 1)(4 5 6 7)(1 8 10 5)(2 6 11 9)
                         (1 2 9 8)(5 10 11 6)(8 9 11 10)); }}
);
""")
        (root/'split.json').write_text(str(a))
    for k,v in dict(endTime=count/30,deltaT=1/(30*steps),writeControl='adjustableRunTime',
                    writeInterval=1/30,writeCompression='off',adjustTimeStep='yes',
                    maxCo=.45,maxAlphaCo=.32,maxDeltaT=1/(30*steps)).items():
        replace(system/'controlDict',k,v)
    replace(props/'transportProperties','sigma',.072)
    replace(props/'g','value','(9.81 0 0)')
    # Reference pressure at the open boundary. Otherwise the hydrostatic
    # correction changes by ~47 kPa as liquid crosses the outlet patch.
    (props/'hRef').write_text('''FoamFile
{
    format ascii;
    class uniformDimensionedScalarField;
    object hRef;
}
dimensions [0 1 0 0 0 0 0];
value 4.8;
'''.replace('value 4.8;', 'value 2.7;' if scene=='impact' else 'value 4.8;'))
    schemes = system/'fvSchemes'
    schemes.write_text(schemes.read_text().replace('Gauss LUST grad(U)','Gauss upwind'))
    replace(props/'dynamicMeshDict','dynamicFvMesh','staticFvMesh')
    replace(props/'cloudProperties','faceZones','()')
    replace(props/'cloudProperties','dMax',1.25*4.8/n)
    pressure = root/'0'/'p_rgh'
    # The stock cross-flow case has a total-pressure outlet. At the end
    # of a falling jet this can stop the jet and flood the sampling window.
    # The side openings see reverse air flow. Prescribe total pressure
    # there to avoid accelerating air along the top of the window.
    kind = ('totalPressure; p0 uniform 0' if scene=='impact' else 'fixedValue')
    pressure.write_text(re.sub(r'OUTLET\s*\{[^}]*\}',
        f'OUTLET {{ type {kind}; value uniform 0; }}',pressure.read_text()))
    # List points in blockMesh order (X is the fastest axis).
    h = 4.8/n
    pts = [(0,(j+.5)*h,(k+.5)*h) for k in range(n) for j in range(n)]
    data = props/'boundaryData'/'INLET_LIQUID'
    data.mkdir(parents=True)
    (data/'points').write_text(values([vector(p) for p in pts]))
    feed = (Path('bulk/feed')/(scene+'.bin')).read_bytes()
    if count*320>len(feed):
        raise ValueError('Missing inflow samples')
    for frame in range(count+1):
        folder = data/f'{frame/30:.12g}'
        folder.mkdir()
        speed,water = [],[]
        for _,y,z in pts:
            j = int((y-1.2)//.3)
            row = (0,0,0)
            if 0<=j<8:
                lo,hi,*v = struct.unpack_from('<5d',feed,min(frame,count-1)*320+40*j)
                if lo<=z<hi:
                    row = v
            speed.append(vector(row))
            water.append('1' if row[0] else '0')
        (folder/'U').write_text(values(speed))
        (folder/'alpha.water').write_text(values(water))
    for name,val in [('U','(0 0 0)'),('alpha.water','0')]:
        path = root/'0'/name
        text = re.sub(r'INLET_LIQUID\s*\{[^}]*\}',f'''INLET_LIQUID
    {{
        type timeVaryingMappedFixedValue;
        mapMethod nearest;
        value uniform {val};
    }}''',path.read_text())
        if scene=='impact' and name=='alpha.water':
            pool = values(['0']*(a*n*n)+['1']*((n-a)*n*n))
            text = re.sub(r'internalField\s+uniform\s+0;',f'internalField nonuniform List<scalar>\n{pool};',text)
        if name=='U':
            text = re.sub(r'OUTLET\s*\{[^}]*\}',
                'OUTLET { type pressureInletOutletVelocity; value uniform (0 0 0); }',text)
        else:
            text = re.sub(r'OUTLET\s*\{[^}]*\}',
                'OUTLET { type inletOutlet; inletValue uniform 0; value uniform 0; }',text)
        path.write_text(text)


if __name__=='__main__':
    _,out,case,n,steps,frames = sys.argv
    write_case(Path(out),case,int(n),int(steps),int(frames))
