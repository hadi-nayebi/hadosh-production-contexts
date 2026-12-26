import os, sys, json, tempfile, hashlib, types
sys.path.insert(0, os.path.expanduser('~/workspace/projects/section-zero-blender/draft'))
import draft_core as D
R=[]
def ok(name,cond,info=''): R.append((name,bool(cond),info)); print(('PASS ' if cond else 'HOLE ')+name, info)
NS=types.SimpleNamespace
T=tempfile.mkdtemp(prefix='rdp4-')
def mk(p,b=b'x'):
    os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'wb').write(b); return p
shot=mk(f'{T}/proj/unit3-build/shot.blend')
A=mk(f'{T}/proj/unit3-build/assets/u3_props.blend')
G=mk(f'{T}/proj/kit/assets/grid.blend')
W=mk(f'{T}/abs/workshop_set.blend')
TX=mk(f'{T}/proj/kit/assets/tex/grain.png')
TXW=mk(f'{T}/abs/tex/wood.png')
FN=mk(f'{T}/proj/kit/fonts/DM.ttf')
# Blender after load: every relative lib path is relative to the SHOT
la=NS(name='u3_props',filepath='//assets/u3_props.blend',packed_file=None)
lg=NS(name='grid',filepath='//../kit/assets/grid.blend',packed_file=None,parent=la)       # indirect via u3_props
lw=NS(name='ws',filepath=W,packed_file=None,parent=lg)                                    # indirect depth 2, absolute
# 'wrong rule' decoy: grid relative to u3_props dir
decoy=mk(f'{T}/proj/unit3-build/kit/assets/grid.blend',b'STALE')
img_g=NS(name='grain',filepath='//tex/grain.png',library=lg,users=1,packed_file=None,source='FILE')  # owned by grid lib
img_w=NS(name='wood',filepath='//tex/wood.png',library=lw,users=1,packed_file=None,source='FILE')    # owned by abs lib depth2
fnt=NS(name='dm',filepath='//../../kit/fonts/DM.ttf',library=la,users=1,packed_file=None)            # owned by u3_props
data=NS(libraries=[la,lg,lw],images=[img_g,img_w],fonts=[fnt],volumes=[],cache_files=[],movieclips=[])
got={(k,p) for k,p,_ in D.input_files(data,shot)}
ok('P1 indirect chain mixed abs/rel resolves to real files', ('library',G) in got and ('library',W) in got and ('library',A) in got, str(sorted(got)))
ok('P1b decoy at parent-relative location never bound', all(p!=decoy for _,p in got))
ok('P2 image owned by indirect lib resolves against that lib file', ('image',TX) in got)
ok('P2b image owned by abs depth-2 lib', ('image',TXW) in got)
ok('P2c font owned by direct lib (climbing ..)', ('font',FN) in got)
# real bpy.path.abspath reimplemented from scripts/modules/bpy/path.py (independent of draft_core)
def bpy_abspath(path,*,start=None,library=None):
    if path.startswith('//'):
        if library: start=os.path.dirname(bpy_abspath(library.filepath))
        return os.path.join(os.path.dirname(shot) if start is None else start, path[2:])
    return path
ok('P3 in-Blender fidelity check agrees with bpy.path.abspath on the chain', D.abspath_mismatches(data,shot,bpy_abspath)==[])
def wrong_abspath(path,*,start=None,library=None):  # parent-relative rule
    if path.startswith('//') and library is None:
        for l in data.libraries:
            if l.filepath==path and getattr(l,'parent',None):
                return os.path.join(os.path.dirname(bpy_abspath(l.parent.filepath)),path[2:])
    return bpy_abspath(path,start=start,library=library)
ok('P3b fidelity check catches a parent-relative rule', D.abspath_mismatches(data,shot,wrong_abspath)!=[])
# samples
top=D.render_preset.PRESET['samples']
for v,good in [(None,True),(1,True),(top,True),(0,False),(top+1,False),(True,False),(2.0,False),('1',False),(-1,False)]:
    try: D._samples(v); r=True
    except ValueError: r=False
    except Exception as e: r='crash '+type(e).__name__
    ok(f'P4 samples {v!r} accepted={good}', r==good, str(r))
rows=[('engine',True,'CYCLES'),('samples',False,1),('resolution',True,(1280,720)),('percent',False,30),('fps',True,30),('filter type',True,'BLACKMAN_HARRIS'),('filter width',True,1.5),('view',True,'Standard'),('motion blur off',True,True),('denoise off',True,True),('dof off',True,True)]
ok('P5 preset_diff passes percent 30 samples 1', D.preset_diff(rows,30,1)==[], str(D.preset_diff(rows,30,1)))
ok('P5b preset_diff refuses samples row 1 when draft says 3', D.preset_diff(rows,30,3)!=[])
rows2=rows+[('frame step',False,3)]
ok('P5c unknown frame-step row refused (step never a scene change)', D.preset_diff(rows2,30,1)!=[])
# manifest lifecycle
chunk={'id':'c01','start':1,'end':10}
fold=f'{T}/draft/u3/c01'; os.makedirs(fold)
r=D.prep_chunk(fold,'u3',chunk,shot,3,30,1)
inp=D.collect_inputs(data,shot)
D.bind_inputs(fold,'u3','c01',shot,inp,3,30,1)
for f in D.render_frames(chunk,3): mk(os.path.join(fold,D.PATTERN%f),b'png')
ok('P6 bound chunk clean at same params', D.manifest_problems(fold,'u3',chunk,D.sha256_file(shot),3,30,1)==[], str(D.manifest_problems(fold,'u3',chunk,D.sha256_file(shot),3,30,1)))
p=D.manifest_problems(fold,'u3',chunk,D.sha256_file(shot),3,30,3)
ok('P6b samples change named', any('samples' in x for x in p), str(p))
open(G,'ab').write(b'edit')
p=D.manifest_problems(fold,'u3',chunk,D.sha256_file(shot),3,30,1)
ok('P7 edit of indirect real library forces re-draw', any(G in x for x in p), str(p))
open(TX,'ab').write(b'edit')
p=D.manifest_problems(fold,'u3',chunk,D.sha256_file(shot),3,30,1)
ok('P7b edit of image owned by indirect lib named', any(TX in x for x in p))
m=json.load(open(os.path.join(fold,'manifest.json'))); m.pop('samples'); json.dump(m,open(os.path.join(fold,'manifest.json'),'w'))
mm,why=D.read_manifest(fold)
ok('P8 manifest without samples = unknown provenance', mm is None, str(why))
moved=D.prep_chunk(fold,'u3',chunk,shot,3,30,1)['moved']
ok('P8b prep re-draws all frames of a no-samples manifest', sorted(moved)==D.render_frames(chunk,3), str(moved))
# bind with different samples than prep -> refused
try: D.bind_inputs(fold,'u3','c01',shot,inp,3,30,2); r='accepted'
except SystemExit as e: r=str(e)[:80]
ok('P9 Blender stage at samples differing from prep refused', r!='accepted', r)
json.dump([x for x in R],open('probe.json','w'),indent=1)
print('HOLES',sum(1 for x in R if not x[1]),'of',len(R))
