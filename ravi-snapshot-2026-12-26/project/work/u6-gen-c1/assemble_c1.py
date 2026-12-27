"""Assemble U6 C1 draft MP4 from draft/u6/c01 frames (every 3rd, held 3x)
+ unit6 audio first 702 frames. No draft/u6/chunks.json table exists, so
assemble_draft.py/film_gate cannot run; this mirrors its seq_args/encode."""
import os, subprocess, sys, json, hashlib
ROOT = '/home/hatch/workspace/projects/section-zero-blender'
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import encode as E
frames_dir = os.path.join(ROOT, 'draft/u6/c01')
work = os.path.join(ROOT, 'work/u6-gen-c1/assemble-work')
os.makedirs(work, exist_ok=True)
for name in os.listdir(work):
    if name.startswith('p_'): os.unlink(os.path.join(work, name))
grid = [f for f in range(1, 703) if (f - 1) % 3 == 0]
missing = [f for f in grid if not os.path.isfile(os.path.join(frames_dir, 'f_%04d.png' % f))]
print('grid frames', len(grid), 'missing', missing)
if missing: sys.exit(2)
held = []
for f in range(1, 703):
    held.append(max(g for g in grid if g <= f))
for k, f in enumerate(held, 1):
    os.symlink(os.path.join(frames_dir, 'f_%04d.png' % f), os.path.join(work, 'p_%05d.png' % k))
out = '/home/hatch/workspace/your_files/unit6-c1/Unit-06-C1-draft.mp4'
os.makedirs(os.path.dirname(out), exist_ok=True)
wav = os.path.join(ROOT, 'unit6-build/audio/u6-gen.wav')
cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-framerate', '30',
       '-i', os.path.join(work, 'p_%05d.png'), '-i', wav,
       '-map', '0:v', '-map', '1:a', *E.VIDEO, '-threads', '2',
       '-af', 'atrim=start=0:end=%.6f,asetpts=PTS-STARTPTS' % (702 / 30),
       *E.AUDIO, '-frames:v', '702', '-shortest', *E.MUX, out]
print(' '.join(cmd))
r = subprocess.run(cmd, capture_output=True, text=True)
print('ffmpeg rc', r.returncode, r.stderr[-500:])
if r.returncode: sys.exit(r.returncode)
probe = subprocess.check_output(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0',
    '-show_entries', 'stream=nb_read_frames,width,height,codec_name', '-of', 'json', out], text=True)
print(probe)
print('sha256', hashlib.sha256(open(out, 'rb').read()).hexdigest(), 'bytes', os.path.getsize(out))
