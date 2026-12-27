# A00: run u5_timemap.py with open / retime / save timed separately (Dec 24, 2026).
import bpy, sys, time, json
T_OPEN_DONE = time.time()
SRC = '/home/hatch/workspace/projects/section-zero-blender/origin-grid/grammar/u5_timemap.py'
code = open(SRC).read()
assert code.count('bpy.ops.wm.save_as_mainfile(') == 1
TM = {}
def _timed_save(**kw):
    TM['retime_end'] = time.time()
    sc = bpy.context.scene
    assert (sc.frame_start, sc.frame_end) == (1, 3236), (sc.frame_start, sc.frame_end)
    r = bpy.ops.wm.save_as_mainfile(**kw)
    TM['save_end'] = time.time()
    return r
code = code.replace('bpy.ops.wm.save_as_mainfile(', '_timed_save(')
g = {'__name__': '__main__', '__file__': SRC, '_timed_save': _timed_save}
g['__file__'] = SRC
exec(compile(code, SRC, 'exec'), g)
json.dump({'python_start_epoch': T_OPEN_DONE, 'retime_s': round(TM['retime_end'] - T_OPEN_DONE, 2),
           'save_s': round(TM['save_end'] - TM['retime_end'], 2), 'save_end_epoch': TM['save_end']},
          open(sys.argv[-1].replace('.json', '-times.json'), 'w'), indent=1)
print('A00 TIMES', TM)

# A00r: dump the camera of the saved base, all frames, same format as u5-camera-existing.json
import os
CAM_OUT = os.environ.get('A00_CAM_DUMP')
if CAM_OUT:
    t0 = time.time()
    sc = bpy.context.scene; cam = sc.camera; cd = cam.data
    assert (sc.frame_start, sc.frame_end) == (1, 3236)
    fr = {}
    for f in range(1, 3237):
        sc.frame_set(f)
        fr[str(f)] = [[round(v, 6) for v in row] for row in cam.matrix_world]
    rs = sc.render
    json.dump({'frame_end': sc.frame_end, 'res': [rs.resolution_x, rs.resolution_y, rs.resolution_percentage],
               'lens': cd.lens, 'sensor': [cd.sensor_width, cd.sensor_height, cd.sensor_fit],
               'shift': [cd.shift_x, cd.shift_y], 'cam_name': cam.name, 'frames': fr,
               'source': os.path.basename(bpy.data.filepath), 'note': 'A00r dump, fixed A00c timemap'},
              open(CAM_OUT, 'w'))
    print('A00 CAMDUMP', CAM_OUT, len(fr), 'frames', round(time.time() - t0, 1), 's')
