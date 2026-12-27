"""Inspect the saved B079.5 journey and its two local maps in Blender.

blender -b --disable-autoexec -t 2 Picture-08-GEN.blend \
    --python-exit-code 1 -P interiorcheck.py -- evidence/interior.json

The trace and contrast are read from the saved animation curves. Named
frames use the evaluated camera and the actual linked cone transforms.
These checks concern geometry and timing. Review the picture separately.
"""
import argparse
import hashlib
from itertools import combinations
import json
from math import sin, cos, degrees, atan2
from pathlib import Path
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector as V


def fc(ob, key, i=0):
    return ob.animation_data.action.fcurves.find(key,index=i)


def on_curve(points,u):
    t=u*(len(points)-1)
    i=max(0,min(len(points)-2,int(t)))
    return points[i].lerp(points[i+1],t-i)


def segment_gap(p,a,b):
    v=b-a
    k=max(0.,min(1.,(p-a).dot(v)/max(v.length_squared,1.e-12)))
    return (p-a-v*k).length


def survey(scene):
    o=scene.objects
    stage=o['ATLAS • Concept sphere']
    stroke=o['Projected journey']
    light=o['Trace light']
    trace=o['Hidden journey • projection']
    point=o['Pale yellow point']
    group=bpy.data.collections['05 • Through the shell']
    failures=[]
    def check(ok, message):
        if not ok and message not in failures:
            failures.append(message)
    def pixel(v):
        p=world_to_camera_view(scene,scene.camera,v)
        check(p.z>0,'Geometry behind the camera')
        return V((1280.*p.x,720.-720.*p.y))

    fps=scene.render.fps/scene.render.fps_base
    start,end=scene.frame_start,scene.frame_end
    check(fps==30 and start==1 and end>=1230,'Unexpected frame clock')
    check(point.parent==o['ATLAS • Local chart'],'Inherited point moved off the sphere chart')
    record={'frames':[start,end],'fps':fps,'cue':'B079.5','projection_px':[1280,720],
            'scene_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()}
    xyz=[q.co.xyz.copy() for q in stroke.data.splines[0].points]
    entry=V((sin(-.720)*cos(-.205),sin(-.205),cos(-.720)*cos(-.205)))
    check(point.parent==trace.parent and stroke.parent==trace and light.parent==trace and
          (entry-point.location).length<1.e-6 and (xyz[0]-entry).length<1.e-6,
          'The route must start at the same illuminated surface point')
    radius=max(q.length for q in xyz)
    check(radius<=1.000001 and xyz[-1].length<.96 and xyz[-1].length>.05 and
          stroke.data.splines[0].points[-1].radius<.02,
          'The route must taper away inside the shell without fixing an origin')
    draw=fc(stroke.data,'bevel_factor_end')
    travel=range(991,1112)
    fractions=[draw.evaluate(f) for f in travel]
    check(fractions[0]<.001 and fractions[-1]>.999 and
          all(b>=a-1.e-7 for a,b in zip(fractions,fractions[1:])),
          'The journey is incomplete or reverses')
    positions=[V(tuple(fc(light,'location',i).evaluate(f) for i in range(3))) for f in travel]
    drift=max((p-on_curve(xyz,q)).length for p,q in zip(positions,fractions))
    check(drift<.0001,'The moving light separates from the growing route')
    record['route']={'points':len(xyz),'max_radius':radius,'light_checks':len(travel),
                     'frames':[travel[0],travel[-1]],'peak_light_error_r':drift}

    maps=[]
    for i in (1,2):
        hub=o[f'Interior map | {i}']
        grid=o[f'Interior {i} | floor']
        n=hub['trace_point']
        tangent=(xyz[n]-xyz[n-1]).normalized().dot((xyz[n+1]-xyz[n]).normalized())
        check(hub.parent==trace and (xyz[n]-hub.location).length<1.e-6 and tangent>.997,
              'Local origin detached from the path or located at a kink')
        check(grid.parent==hub and grid.get('grid_asset') and grid.location.length<1.e-6 and
              any(m.type=='NODES' and m.node_group and m.node_group.library for m in grid.modifiers),
              'Local grid missing or detached from the shared library')
        shafts=[b for b in hub.children if b.name.endswith(' · shaft')]
        checks=[(b,o[b.name.removesuffix('shaft')+'head']) for b in shafts]
        check(len(shafts)==8 and all(head.parent==hub and head.data.library and b.get('bend',0)>0 and
              b.type=='CURVE' and b.data.splines[0].points[0].co.xyz.length<1.e-6 for b,head in checks),
              'Each local map needs eight curved bearings and linked heads')
        arrive=next(f for f,q in zip(travel,fractions) if q>=n/(len(xyz)-1))
        opens=min(b['opening'][0] for b in shafts)
        full=max(b['opening'][1] for b in shafts)
        check(opens>=arrive and full-opens>=30,'Map opens before arrival or grows too quickly')
        maps.append((hub,grid,checks,dict(index=i,trace_point=n,arrival=arrive,tangent_dot=tangent,
                     bearing_count=len(checks),opening_frames=[opens,full])))
    first,second=[m[3]['opening_frames'] for m in maps]
    check(first[0]+30<=second[0] and first[1]<=second[1] and second[1]<=1148,
          'Separate the two map entrances')
    record['maps']=[m[3] for m in maps]

    gain=fc(stage,'["Interior contrast"]')
    parts=[p for p in group.objects if p.type!='EMPTY' and p!=point]
    outside=[f for f in range(start,end+1) if f<991 or f>=1221]
    spill=max(abs(gain.evaluate(f)-1.) for f in outside)
    check(spill<1.e-6,'Point contrast changes outside the interior shot')
    visibility=[fc(p,'hide_render') for p in parts]
    check(all(c.evaluate(f)>.5 for c in visibility for f in outside),
          'Interior geometry visible outside the inspection window')
    record['outside']={'frames_checked':len(outside),'peak_contrast_change':spill,'parts':len(parts)}
    hold={second[1],*range(1150,1181,5)}
    samples=sorted({start,990,1007,1040,1060,1080,1100,1120,*hold,1190,1200,1210,1230,end})
    result=[]
    for f in samples:
        scene.frame_set(f)
        if f<=990 or f>=1210:
            check(not any(not p.hide_render for p in parts),'Late or early geometry at frame '+str(f))
        if f not in hold:
            continue
        path=[pixel(trace.matrix_world@q) for q in xyz]
        tips=[]
        radii=[]
        drift=[]
        angles=[]
        for hub,grid,pairs,_ in maps:
            check(not grid.hide_render and grid['grid_alpha']>.5 and abs(grid['grid_alpha']-grid.color[3])<1.e-6,
                  'Grid hidden or its opacity control is disconnected')
            origin=pixel(hub.matrix_world.translation)
            axis=pixel(grid.matrix_world@V((1,0,0)))-origin
            angles.append(abs(degrees(atan2(axis.y,axis.x))))
            for shaft,head in pairs:
                check(not shaft.hide_render and not head.hide_render and head.color[3]>.8,
                      'A local bearing is hidden during the shared hold')
                apex=head.matrix_world@V((0,0,1))
                p=pixel(apex)
                drift.append((hub.matrix_world.inverted()@apex-V(shaft['target'])).length)
                tips.append(p)
                radii.append((p-origin).length)
        rows={'frame':f,'shortest_arrow_px':min(radii),'peak_grid_roll_deg':max(angles),
              'minimum_tip_spacing_px':min((p-q).length for p,q in combinations(tips,2)),
              'minimum_tip_to_path_px':min(segment_gap(p,a,b) for a,b in zip(path,path[1:]) for p in tips),
              'peak_tip_error_r':max(drift)}
        check(max(drift)<.0001,'A linked head misses its intended endpoint')
        check(rows['shortest_arrow_px']>38 and rows['minimum_tip_spacing_px']>16 and
              rows['minimum_tip_to_path_px']>7 and max(angles)<8,
              'Map legibility or grid level at frame '+str(f))
        result.append(rows)
    record.update(scene_samples=samples,hold=result,ok=not failures,issues=failures)
    return record


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    result=survey(bpy.context.scene)
    args.output.parent.mkdir(exist_ok=True,parents=True)
    args.output.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    if not result['ok']:
        raise ValueError(' | '.join(result['issues']))
    print('Checked the projected interior route and both local maps through frame',result['frames'][1])


if __name__=='__main__':
    main()
