"""QA for Unit 2 v1 video + stitch + comparison sheet.
- frame count/format, black frames, flicker (luma jumps), duplicate runs vs expected stills
- unchanged ranges: v1 frame == Cut 13 frame at the remapped position (mean abs diff small)
- comparison-sheet.jpg: before/after at mid-flight frames with changed areas boxed
- stitch: Unit 1 FINAL last frames -> v1 first frames; v1 last -> Cut 13 Unit 3 first; audio seams (click check)"""
import json, subprocess as sp, numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
H = '/home/hatch/workspace/projects/section-zero-blender/'; W = H + 'unit2-ravi-v1/'
V = W + 'Unit-02-Ravi-v1.mp4'; F13 = H + 'work/film13.mp4'
PAUSES = [(575, 13), (775, 16), (1020, 16), (1355, -70), (1900, -9), (2182, 15), (2445, -5), (2700, -10)]
def shift(f): return f + sum(d for p, d in PAUSES if f > p)
def read_all(v, ss=0, n=None, scale=(320, 180)):
    cmd = ['ffmpeg', '-v', 'error', '-ss', '%.4f' % ss, '-i', v] + (['-frames:v', str(n)] if n else []) + ['-vf', 'scale=%d:%d' % scale, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    raw = sp.run(cmd, stdout=sp.PIPE).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, scale[1], scale[0], 3).astype(np.int16)
def one(v, f, film_offset=0.0):
    raw = sp.run(['ffmpeg', '-v', 'error', '-ss', '%.4f' % max(0, film_offset + (f - 1) / 30 - 0.005), '-i', v, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=sp.PIPE).stdout
    return Image.frombytes('RGB', (1280, 720), raw)
Q = {}
pr = json.loads(sp.check_output(['ffprobe', '-v', 'error', '-count_frames', '-show_entries', 'stream=codec_type,width,height,r_frame_rate,nb_read_frames,sample_rate,channels', '-of', 'json', V]))
Q['streams'] = pr['streams']; import os; Q['size_MB'] = round(os.path.getsize(V) / 1e6, 2)
v1 = read_all(V); old = read_all(F13, 43.0, 2782)
n = len(v1); Q['frames'] = n
luma = v1.mean((1, 2, 3)); Q['black_frames'] = int((luma < 8).sum())
jumps = np.abs(np.diff(luma)); Q['max_luma_jump'] = float(jumps.max()); Q['luma_jump_frames_over_6'] = [int(i + 2) for i in np.where(jumps > 6)[0]]
# flicker = A->B->A pattern
fl = []
for i in range(1, n - 1):
    a, b, c = v1[i - 1], v1[i], v1[i + 1]
    if np.abs(a - c).mean() < 0.3 and np.abs(a - b).mean() > 2: fl.append(i + 1)
Q['flicker_frames'] = fl
# unchanged ranges compare with Cut 13 (changed: sign 1-9, flights + Unit 1 landing bounces)
changed_new = set()
for a, b in [(1, 10), (34, 175), (175, 360), (700, 845), (1500, 1600), (1751, 1800), (417, 457), (1080, 1110), (1271, 1307), (1407, 1446), (1677, 1698), (2246, 2264), (2438, 2459)]: changed_new |= set(range(a, b + 1))
diffs = []; worst = []
for f in range(1, 2783):
    g = shift(f)
    if any(p < f <= p - d for p, d in PAUSES if d < 0): continue
    if g in changed_new or g > n: continue
    m = float(np.abs(v1[g - 1] - old[f - 1]).mean()); diffs.append(m); worst.append((m, f, g))
worst.sort(reverse=True)
Q['unchanged_frames_compared'] = len(diffs); Q['unchanged_mean_absdiff'] = round(float(np.mean(diffs)), 3); Q['unchanged_worst5'] = worst[:5]
# inserted pause frames are copies of a still: check dup runs at insert points
Q['inserted_holds_static'] = {}
for p, d in PAUSES:
    if d > 0:
        g = shift(p); seg = v1[g - 1:g + d + 1]; Q['inserted_holds_static'][p] = round(float(np.abs(np.diff(seg, axis=0)).mean()), 3)
# comparison sheet: (label, old frame, new frame)
pairs = [('LANGUAGE MODELS sign edge on the back bench', 3, 3), ('canoe card mid-flight', 50, 50), ('yacht card apex', 81, 81), ('canoe card first bounce top', 61, 61), ('counter 4 pops out of the printed 4', 186, 186), ('counter hop to yacht', 348, 348),
         ('galleon trade card in flight', 713, shift(713)), ('size card in flight', 1592, shift(1592)), ('size card bounce', 1606, shift(1606)), ('era ticket in flight', 1784, shift(1784)), ('after the shortened section pause', 1436, shift(1436))]
font = ImageFont.load_default(); tiles = []
for lab, fo, fn in pairs:
    A = one(F13, fo, 43.0); B = one(V, fn)
    d = np.abs(np.asarray(A, np.int16) - np.asarray(B, np.int16)).max(2) > 24
    ys, xs = np.where(d)
    for im, t in ((A, 'BEFORE Cut 13 F%d' % fo), (B, 'AFTER v1 F%d' % fn)):
        dr = ImageDraw.Draw(im)
        if len(xs): dr.rectangle([xs.min() - 6, ys.min() - 6, xs.max() + 6, ys.max() + 6], outline=(255, 0, 0), width=4)
        dr.rectangle([0, 0, 1280, 34], fill=(0, 0, 0)); dr.text((10, 10), t + ' - ' + lab, fill=(255, 255, 255), font=font)
    row = Image.new('RGB', (1280, 360)); row.paste(A.resize((640, 360)), (0, 0)); row.paste(B.resize((640, 360)), (640, 0)); tiles.append(row)
sheet = Image.new('RGB', (1280, 360 * len(tiles)))
for i, t in enumerate(tiles): sheet.paste(t, (0, 360 * i))
sheet.save(W + 'comparison-sheet.jpg', quality=85)
# stitch picture
u1 = read_all(H + 'unit1-final/Unit-01-Ravi-FINAL.mp4', 1350 / 30, 6); u3 = read_all(F13, 4072 / 30, 3)
Q['stitch_u1_last_vs_u2_first'] = round(float(np.abs(u1[-1] - v1[0]).mean()), 2)
Q['stitch_u1_motion_last2'] = round(float(np.abs(u1[-1] - u1[-2]).mean()), 2)
Q['stitch_u2_last_vs_u3_first'] = round(float(np.abs(v1[-1] - u3[0]).mean()), 2)
Q['stitch_cut13_u2_last_vs_u3_first'] = round(float(np.abs(old[-1] - u3[0]).mean()), 2)
# audio seams (WAV level): step at joins
def seam(a, b):
    return round(float(np.abs(a[-1] - b[0]).max()), 4), round(float(np.abs(np.diff(a[-200:], axis=0)).max()), 4)
mixv1, R = sf.read(W + 'work/audio/u2-v1.wav', dtype='float64')
u1a = sf.read(H + 'unit1-final/work/u1-final-mix.wav', dtype='float64')[0] if os.path.exists(H + 'unit1-final/work/u1-final-mix.wav') else None
m4 = sf.read(H + 'work/cut13/Audio/Mix-04.flac', dtype='float64')[0] if os.path.exists(H + 'work/cut13/Audio/Mix-04.flac') else None
Q['audio_seam_u2v1_to_u3'] = dict(step=seam(mixv1, m4)[0], typical_sample_step_at_end=seam(mixv1, m4)[1]) if m4 is not None else 'Mix-04 missing'
if u1a is not None: Q['audio_seam_u1_to_u2v1'] = dict(step=seam(u1a, mixv1)[0], typical=seam(u1a, mixv1)[1])
json.dump(Q, open(W + 'logs/qa_v1.json', 'w'), indent=1, default=str); print(json.dumps(Q, indent=1, default=str))
