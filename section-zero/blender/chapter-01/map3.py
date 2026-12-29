"""Chapter 1, Unit 3. Generate the dictionary, map and its shutter print from GEN inputs."""
from pathlib import Path
import json
import math
import sys

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / 'unit3-build'
sys.path[:0] = [str(ROOT / 'kit'), str(ROOT)]
import bpy
import build_unit as gen
import arrow_tips
from u3 import exposure as shutter
from u3 import launch, register, workshop


def read(name):
    return json.loads((SOURCE / f'{name}.json').read_bytes())


def hold(sc, spec, shift):
    """Offset a single scheduled pose. The hold is produced by the common scheduler."""
    if not shift:
        return
    frame = spec['frame']
    obj = sc.objects[spec['object']]
    assert not obj.animation_data.action.fcurves.find('delta_location', index=0)
    x = obj.delta_location.x
    for f, v in ((frame-1, x), (frame, x+shift), (frame+1, x)):
        obj.delta_location.x = v
        obj.keyframe_insert('delta_location', index=0, frame=f)
    for p in obj.animation_data.action.fcurves.find('delta_location', index=0).keyframe_points:
        p.interpolation = 'CONSTANT'


def verify(sc, directory):
    tracks = json.loads(sc['R4 | Dictionary'])
    crt = json.loads(sc['R4 | CRT'])
    assert len(tracks) == len({row[0] for row in tracks}) == 16
    assert sum(a == 1666 for n,a,t,b in tracks) == 2
    assert sum(a == 2503 for n,a,t,b in tracks) == 7
    assert crt == [['−5', 17, 55, 'Ink | −5']]
    assert (sc.frame_start, sc.frame_end) == (1, 4084)
    assert all(name not in sc.objects for name in read('omissions'))
    assert all(name in sc.objects for name in ('Hub | tray','Shaft | yacht','CRT | glass'))
    for name, a, t, b in tracks:
        assert a < t < b
        sc.frame_set(t)
        assert not sc.objects[name].hide_render, name
    sc.frame_set(55)
    assert not sc.objects['Ink | −5'].hide_render
    assert sc.objects['CRT | −5 · 17 • face'].hide_render
    sc.frame_set(3011)
    ob = sc.objects['Photo | Full frame']
    assert not ob.hide_render
    texture, = [n for n in ob.material_slots[0].material.node_tree.nodes if n.type == 'TEX_IMAGE']
    assert texture.image.name == sc['unit3_exposure'] and texture.image.packed_file
    sc.frame_set(4084)
    pins = [o.name for o in sc.objects if o.name.startswith('Map pin | ') and not o.hide_render]
    assert len(pins) == 12, pins
    return dict(dictionary=tracks, crt=crt, exposure=sc['B033 exposure sha256'], pins=pins)


def generate(out_path, controls=None, exposure=None):
    """Build from an empty scene. An optional exposure must be verified by the planner."""
    target = Path(out_path).resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    params = read('controls')
    params.update(controls or {})
    if set(params) != {'flight_top', 'print_shift', 'hold_shift'} or not all(
            type(v) in (int, float) and math.isfinite(v) for v in params.values()):
        raise ValueError('Unit 3 accepts finite numeric flight_top, print_shift and hold_shift.')
    layout = read('layout')

    def hooks(phase, sc, d):
        if phase == 'finish':
            workshop.install(sc, layout, gen.spec(d,'layout'))
            register.install(sc)
            launch.install(sc, read('flights'), params)
            hold(sc, layout['hold'], params['hold_shift'])
            arrow_tips.install(sc, 3)
            shutter.install(sc, target, layout['shutter'], params['print_shift'], exposure)
            sc['R5 | Removed label connections'] = json.dumps(read('omissions'))
            sc['Map | controls'] = json.dumps(params, sort_keys=True)
    return gen.generate(SOURCE/'spec', hooks=hooks, stages={'verify': verify})
