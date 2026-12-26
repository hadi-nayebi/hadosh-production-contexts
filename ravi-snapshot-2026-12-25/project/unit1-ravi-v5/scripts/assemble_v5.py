"""Assemble Unit-01-Ravi-v5.mp4 from reused (Cut 13 / v4) frames + newly rendered v5 frames."""
import json, os, subprocess, time, shutil
plan = json.load(open('work/plan.json'))
render = set(plan['render']); reuse = {int(k): v for k, v in plan['reuse'].items()}
seq = 'work/seq'; shutil.rmtree(seq, ignore_errors=True); os.makedirs(seq)
src = {}
for f in range(1, 1357):
    if f in render: src[f] = os.path.abspath('work/rendered/%04d.png' % f)
    else:
        v = reuse[f]
        src[f] = v if isinstance(v, str) else os.path.abspath('work/rendered/%04d.png' % v[1])
missing = [f for f, p in src.items() if not os.path.exists(p)]
assert not missing, missing[:10]
for f, p in src.items(): os.symlink(p, '%s/%04d.png' % (seq, f))
json.dump({str(k): v for k, v in src.items()}, open('logs/frame-sources.json', 'w'))
t0 = time.time()
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', seq + '/%04d.png', '-i', 'work/mix-v5.wav',
    '-c:v', 'libx264', '-crf', '15', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000',
    '-movflags', '+faststart', '-shortest', 'Unit-01-Ravi-v5.mp4'], check=True)
print('encoded', round(time.time() - t0, 1), 's', os.path.getsize('Unit-01-Ravi-v5.mp4') / 1e6, 'MB')
