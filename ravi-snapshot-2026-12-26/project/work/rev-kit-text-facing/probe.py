import json, os, sys, tempfile, collections
ROOT=os.path.expanduser('~/workspace/projects/section-zero-blender'); sys.path.insert(0, os.path.join(ROOT,'kit'))
import asset_place as ap
# census 1: live U6 anim rotation path spellings
a=json.load(open(os.path.join(ROOT,'unit6-build/spec/anim.json')))
paths=collections.Counter(c.get('path') for k in ('channels','static') for c in a.get(k) or [] if isinstance(c,dict))
rot={p:n for p,n in paths.items() if p and 'rot' in str(p)}
print('anim rotation-ish paths', rot, 'outside startswith-rotation', sum(n for p,n in rot.items() if not p.startswith('rotation')))
# census 2: spec filenames case variants units1-6
bad=[]
for u in range(1,7):
 d=os.path.join(ROOT,'unit%d-build/spec'%u)
 bad += [f for f in os.listdir(d) if f.lower().endswith('-facing.json') and not f.endswith('-facing.json')]
print('case-variant facing filenames live', bad)
# census 3: constraints in reference dump + layout
dump=json.load(open(os.path.join(ROOT,'unit6-build/dump/dump-v5g.json')))
print('ref dump objects', len(dump['objects']), 'constraints', sum(len(o.get('constraints') or []) for o in dump['objects']))
lay=json.load(open(os.path.join(ROOT,'unit6-build/spec/layout.json')))['objects']
print('layout objects', len(lay), 'constraints', sum(len(r.get('constraints') or []) for r in lay.values()))
# unseen plants
decl=json.load(open(os.path.join(ROOT,'unit6-build/spec-pending/u6-facing.json')))
for path in ('delta_rotation_euler','pose.bones["x"].rotation_quaternion'):
 try: ap.facing_plan(decl, lay, {'channels':[{'owner':'Follow cutter','path':path}]}); print('plant',path,'ACCEPTED')
 except AssertionError: print('plant',path,'refused')
with tempfile.TemporaryDirectory() as d:
 open(os.path.join(d,'U6-Facing.json'),'w').write('{}'); print('plant U6-Facing.json ->', ap.facing_layer_name(d))
class C:
 def __init__(s,name,axis='TRACK_Z',target=None,muted=False,influence=1.0):
  s.name,s.type,s.track_axis,s.target,s.mute,s.influence=name,'DAMPED_TRACK',axis,target,muted,influence
class O:
 def __init__(s,name,cons): s.name,s.constraints=name,cons
cam=O('Camera',[]); good=O('Follow cutter',[C(ap.FACING_CONSTRAINT,target=cam)])
eng=O('Drum 1 engraved 00 size',[C('Damped Track',target=cam)])
print('plant undeclared differently-named DampedTrack problems', ap.facing_problems(['Follow cutter'],{'Follow cutter':good},'Camera',[good,eng]))
muted=O('Follow cutter',[C(ap.FACING_CONSTRAINT,target=cam,muted=True,influence=0.0)])
print('plant muted/influence0 problems', ap.facing_problems(['Follow cutter'],{'Follow cutter':muted},'Camera',[muted]))
# overlay vs live intended-differences
o=json.load(open(os.path.join(ROOT,'work/kit-text-facing/spec-overlay/intended-differences.json')))['entries']
l=json.load(open(os.path.join(ROOT,'unit6-build/spec/intended-differences.json')))['entries']
oset={json.dumps(e,sort_keys=True) for e in o}; lset={json.dumps(e,sort_keys=True) for e in l}
print('overlay intended',len(o),'live',len(l),'overlay-only',len(oset-lset),'live-only',len(lset-oset))
