"""U5-GEN-INPUTS inventory: every object of Direction-05-Ravi-v7-land.blend (the Unit 5 Hadi watched,
rendered as Unit-05-Ravi-v7-Ab/Bb/Cb) from the probe census fix-v8/objs.json (probe.log: read v7-land,
Blender 4.3.2). Each object gets exactly one GEN layer; sums to the census. Read-only.
Run from PROJ: python3 work/u5-gen-inputs/inventory.py > work/u5-gen-inputs/inventory.log"""
import json, re, collections, hashlib
P='/home/hatch/workspace/projects/section-zero-blender/'
SRC=P+'unit5-ravi-v2/fix-v8/objs.json'
O=json.load(open(SRC))
print('census',SRC.split('section-zero-blender/')[1],'objects',len(O),'sha256',hashlib.sha256(open(SRC,'rb').read()).hexdigest()[:16])
log=open(P+'unit5-ravi-v2/fix-v8/probe.log').read()
assert 'Direction-05-Ravi-v7-land.blend' in log, 'census is not v7-land'
def fam(n):
    m=re.match(r"^(.*?)(\s*[|•]\s*|\s+[+\u2212-]?\s*\d+$)",n)
    return n.split(' | ')[0].split(' • ')[0].rstrip(' 0123456789+\u2212')
RULES=[  # (layer, test on (name,obj,collection), GEN treatment)
 ('replace:grid_asset', lambda n,o,c: c in ('Origin grid','Common grid'), 'baked per-frame grid segments -> one linked grid asset instance per hub (GRID-IN-U5); never rebuilt piece by piece'),
 ('replace:gn_dash', lambda n,o,c: c in ('Grammar dashes','Grammar landed axes') and not n.startswith('Glow run'), 'per-frame dash rods -> FA-J32 screen-constant GN dash objects (DASH-IN-U5)'),
 ('camera', lambda n,o,c: o['t'] in ('CAMERA',) or c=='00  /  Camera', 'camera rig: location keys kept, aim by Track To empty, up = world Z (RD-J5J9); world-frame path, no camera-derived basis'),
 ('lights', lambda n,o,c: o['t']=='LIGHT' or n.startswith('Light on'), 'light sweep segments + scene lights: kit look'),
 ('photos', lambda n,o,c: c.startswith('01  /'), 'two memory prints: Memory 01 tray (B033 print) and Memory 02 speed (B040 print, must be Unit 4 GEN re-exposure incl. LANGUAGE MODELS sign)'),
 ('axes_labels', lambda n,o,c: c.startswith('02  /') or n.startswith('Axis pill'), 'reference planes, axis rods/ticks, axis pills: world-placed in the film frame, pills face camera by constraint only (RD-U5-FACING, W1)'),
 ('arrows', lambda n,o,c: c.startswith('03  /') or c.startswith('08  /') or n.startswith('Glow run'), '13 boat arrows (shaft/head/pin/nucleus/base/arc) + mean arrow: kit arrow standard, tails on the hub by construction (Stretch To), equal-angle fourth direction'),
 ('tags', lambda n,o,c: c.startswith('04  /') or n.startswith('Tag |'), 'speedboat/houseboat tags: kit/labels.py text objects, style B lowercase 20 px, facing by constraint (RD-U5-LABELS)'),
 ('origins', lambda n,o,c: c.startswith('05  /'), 'local + distant origin markers: Hub | local (O), Hub | distant (FAR = O - D*d4, d4 equal-angle)'),
 ('fleet', lambda n,o,c: c.startswith('09  /'), '13 wire boats: world-placed beside their tips'),
 ('word_study', lambda n,o,c: c.startswith('10  /'), 'boatness card + kindness/darkness words: kit labels/cards, text faces camera by rotation only'),
 ('scene_misc', lambda n,o,c: True, 'scene collection leftovers: named one by one below'),
]
lay=collections.OrderedDict((r[0],[]) for r in RULES)
for n,o in O.items():
    c=o['users'][0] if o['users'] else ''
    for name,test,_ in RULES:
        if test(n,o,c): lay[name].append(n); break
tot=sum(len(v) for v in lay.values()); assert tot==len(O),(tot,len(O))
anim=collections.Counter(); animated=0
for n,o in O.items():
    if o['anim']: animated+=1
    for a in o['anim']: anim[a]+=1
types=collections.Counter(o['t'] for o in O.values())
print('types',dict(types)); print('animated objects',animated,'channel use',dict(anim.most_common()))
out={}
for (name,_,treat) in RULES:
    v=lay[name]; t=collections.Counter(O[n]['t'] for n in v); a=sum(1 for n in v if O[n]['anim'])
    fams=collections.Counter(fam(n) for n in v)
    out[name]=dict(objects=len(v),types=dict(t),animated=a,families=dict(fams.most_common(12)),treatment=treat)
    print(f"{name:20s} {len(v):6d} animated {a:6d} types {dict(t)} families {dict(fams.most_common(6))}")
print('scene_misc names',lay['scene_misc'])
build=sum(len(v) for k,v in lay.items() if not k.startswith('replace:'))
print('sum',tot,'replaced',tot-build,'gen_build_objects',build)
json.dump(dict(source=SRC,objects=len(O),gen_build_objects=build,layers=out,scene_misc=lay['scene_misc']),open(P+'work/u5-gen-inputs/inventory.json','w'),indent=1)
