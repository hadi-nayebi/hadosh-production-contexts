"""U6-GEN-INPUTS hostile probe: every script refuses known-bad input by name (exit 2), and accepts a good one.
Run (cwd PROJ): render-slot/cpulock --job U6-GEN-INPUTS -- nice -n 15 ~/workspace/tools/audioenv/bin/python3 work/u6-gen-inputs/probe.py
"""
import json, os, subprocess, sys, tempfile, shutil
import numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable
T = tempfile.mkdtemp(prefix='u6probe-')
REF = '/x/unit6-ravi-v2/v5-prep/Direction-06-Ravi-v5g-baked.blend'


def obj(name, alpha_full=None):
    fc = []
    if alpha_full is not None:
        fc.append(dict(path='color', idx=3, nkeys=2, span=[1, 2346], vmin=0, vmax=1, v_first=0, v_last=1,
                       first_change=1, last_change=2346, interp=['LINEAR'], dense=False, drawn_keys=None, full=alpha_full))
    return dict(name=name, type='MESH', data=None, colls=['01  /  Fleet'], parent=None, parent_type=None,
                hide_render=False, loc=[0, 0, 0], scale=[1, 1, 1], rot=[0, 0, 0], mats=[], constraints=[], modifiers=[],
                drivers=[], nla=False, action=None, body=None, fcurves=fc)


def scene(**over):
    cam = obj('Camera'); cam['type'] = 'CAMERA'
    objs = [cam, obj('Shaft | canoe', [[1, 2346], [0.0, 1.0]])]
    d = dict(source=REF, scene='06', frames=[1, 2346], fps=30, resolution=[1280, 720, 100], engine='CYCLES',
             view_transform='Standard', camera='Camera', camera_lens=35, camera_sensor=36, camera_markers=[],
             collections=[], libraries=[], fonts=[], images=[], sequencer=False, sounds=[], world=None, world_anim=False,
             compositor=False, counts=dict(objects=len(objs), actions=0, materials=0, meshes=0, curves=0, node_groups=0),
             materials_animated=[], objects=objs)
    d.update(over)
    return d


def put(name, data):
    p = os.path.join(T, name); json.dump(data, open(p, 'w')); return p


def run(args):
    r = subprocess.run([PY] + args, capture_output=True, text=True, cwd=os.path.join(HERE, '..', '..'))
    return r.returncode, (r.stdout + r.stderr).strip().splitlines()[-1:] or ['']


cases = []
good = put('good.json', scene())
cases.append(('inventory accepts a good minimal dump', ['work/u6-gen-inputs/inventory.py', good, os.path.join(T, 'inv.json')], 0, 'INVENTORY OK'))
cases.append(('inventory refuses another blend', ['work/u6-gen-inputs/inventory.py', put('b1.json', scene(source='/x/Direction-06-Ravi-v5b-baked.blend')), os.path.join(T, 'i1.json')], 2, 'not the v5g-baked reference'))
cases.append(('inventory refuses wrong frame range', ['work/u6-gen-inputs/inventory.py', put('b2.json', scene(frames=[1, 2340])), os.path.join(T, 'i2.json')], 2, '1-2346'))
bad3 = scene(); bad3['objects'][1]['fcurves'][0]['full'] = None
cases.append(('inventory refuses a dump without full alpha keys', ['work/u6-gen-inputs/inventory.py', put('b3.json', bad3), os.path.join(T, 'i3.json')], 2, 'keys missing'))
bad4 = scene(); bad4['counts']['objects'] = 99
cases.append(('inventory refuses an object-count mismatch', ['work/u6-gen-inputs/inventory.py', put('b4.json', bad4), os.path.join(T, 'i4.json')], 2, 'count mismatch'))
# map
gf = json.load(open(os.path.join(HERE, 'findings.json')))
cases.append(('map refuses pauses that do not sum to 2346', ['work/u6-gen-inputs/map.py', put('p1.json', [[365, 17], [1613, -10]])], 2, '!= v5g'))
cases.append(('map refuses a malformed pause list', ['work/u6-gen-inputs/map.py', put('p2.json', [[365, 17.0], [1613, -11]])], 2, 'shape'))
bf = json.loads(json.dumps(gf)); bf['voice_gaps']['over'][0]['cut_to_ceiling_frames'] = 999
cases.append(('map refuses a cut longer than its silence', ['work/u6-gen-inputs/map.py', os.path.join(HERE, '..', '..', 'unit6-ravi-v1/logs/pauses.json'), put('f1.json', bf)], 2, 'bad cut'))
bf2 = json.loads(json.dumps(gf)); bf2['voice_gaps']['under'][0]['insert_to_floor_frames'] = 0
cases.append(('map refuses an insert that does not reach the floor', ['work/u6-gen-inputs/map.py', os.path.join(HERE, '..', '..', 'unit6-ravi-v1/logs/pauses.json'), put('f2.json', bf2)], 2, 'bad insert'))
# findings: voice of the wrong length
wav = os.path.join(T, 'short.wav'); sf.write(wav, np.zeros(48000 * 10), 48000)
inv_ok = json.load(open(os.path.join(T, 'inv.json'))) if os.path.exists(os.path.join(T, 'inv.json')) else None
cases.append(('findings refuses a voice track of the wrong length', ['work/u6-gen-inputs/findings.py', good, os.path.join(T, 'inv.json'), wav], 2, 'voice length'))
inv_bad = put('invbad.json', dict(census=dict(reference_sha256='0' * 64)))
cases.append(('findings refuses an inventory from another reference', ['work/u6-gen-inputs/findings.py', good, inv_bad, wav], 2, 'not from the reference'))
fails = 0
for name, args, rc_want, text in cases:
    rc, last = run(args)
    ok = rc == rc_want and text in last[0]
    fails += not ok
    print('%s %-52s rc=%d %s' % ('PASS' if ok else 'FAIL', name, rc, last[0][:120]))
shutil.rmtree(T)
print('PROBE %d/%d' % (len(cases) - fails, len(cases)))
sys.exit(1 if fails else 0)
