"""Time Unit 6 render per stretch, production path (light renderer + ffmpeg
x264 crf20 fast, threads 2, same as unit-06/export.py). One Blender process,
one ffmpeg per stretch; wall time per stretch includes encode flush."""
import sys, os, time, subprocess, json
import bpy
sys.path.insert(0, os.path.expanduser(
    '~/workspace/projects/section-zero-blender/unit6-ravi-v1/work/project/unit-05'))
import light

OUT = os.path.dirname(os.path.abspath(__file__))
STRETCHES = [(1, 30), (300, 329), (600, 629), (900, 929), (1200, 1229),
             (1400, 1429), (1700, 1729), (1910, 1939), (2200, 2229),
             (2317, 2346)]
s = bpy.context.scene
print('SCENE frame_start', s.frame_start, 'frame_end', s.frame_end, flush=True)
t0 = time.monotonic()
r = light.Renderer(s)
print('RENDERER_INIT_S', round(time.monotonic() - t0, 3), flush=True)
results = []
for a, b in STRETCHES:
    out = os.path.join(OUT, 'seg_%d_%d.mp4' % (a, b))
    cmd = ['ffmpeg', '-y', '-nostdin', '-loglevel', 'error', '-f', 'rawvideo',
           '-pix_fmt', 'rgb24', '-s', '1280x720', '-framerate', '30',
           '-i', 'pipe:0', '-vf', 'setsar=0', '-c:v', 'libx264',
           '-preset', 'fast', '-crf', '20', '-threads', '2',
           '-pix_fmt', 'yuv420p', '-video_track_timescale', '15360', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t = time.monotonic()
    for f in range(a, b + 1):
        s.frame_set(f)
        p.stdin.write(r.render())
    p.stdin.close()
    assert p.wait() == 0
    dt = time.monotonic() - t
    results.append({'a': a, 'b': b, 'frames': b - a + 1, 'seconds': dt,
                    's_per_frame': dt / (b - a + 1)})
    print('STRETCH', a, b, 'seconds', round(dt, 3),
          's/frame', round(dt / (b - a + 1), 4), flush=True)
r.close()
json.dump(results, open(os.path.join(OUT, 'results.json'), 'w'), indent=1)
print('DONE total_frames', sum(x['frames'] for x in results),
      'total_seconds', round(sum(x['seconds'] for x in results), 3), flush=True)
