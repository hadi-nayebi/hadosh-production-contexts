# Unit 4 v2 voice + effects (1962 f). Music bed is NOT rebuilt here: the pause list is reported
# for the clean-music rebuild (one continuous run, restarts only at joins).
# Item 23: takes after v1 frame 760 move +6 f. Item 22: B047 take split in its silence
# (take frames 36-54 silent; split at 45) with +28 f of silence inserted; no words cut.
# Run: ~/workspace/tools/audioenv/bin/python build_audio_u4v2.py
import sys, os, json
import numpy as np, soundfile as sf
H = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, H + '/kit')
from timing import remap_fn
OLD = [(318, 10), (655, -27), (760, 8), (1160, 9), (1272, -9), (1272, -8), (1514, 17), (1785, 20)]
FR = 1962; total = FR * 1600
W = remap_fn(OLD)
voice = np.zeros((total, 2))
strips = json.load(open(H + '/work/cut16/opening/sound/u4-strips.json'))['strips']
placed = []
for st in strips:
    t, r = sf.read(H + '/unit1-final/work/snd/04/' + st['id'] + '.wav', dtype='float64')
    assert r == 48000
    if t.ndim == 2: t = t.mean(1)
    a_frame = W(st['start']) + (6 if W(st['start']) > 760 else 0) + (28 if W(st['start']) > 1685 else 0)
    if st['id'] == 'B047':
        split = 45 * 1600
        parts = [(t[:split], a_frame), (t[split:], a_frame + 45 + 28)]
    else:
        parts = [(t, a_frame)]
    for seg, f in parts:
        a = (f - 1) * 1600; seg = seg[:total - a]
        voice[a:a + len(seg)] += seg[:, None]
    placed.append(dict(id=st['id'], v1_frame=W(st['start']), v2_frame=a_frame))
fx, r = sf.read(H + '/unit4-ravi-v2/work/audio/u4-v1-effects-reviewfix.wav', dtype='float64')
assert r == 48000 and len(fx) == 1928 * 1600, (r, len(fx))
fx2 = np.zeros((total, 2))
fx2[:760 * 1600] = fx[:760 * 1600]
fx2[766 * 1600:766 * 1600 + (1685 - 760) * 1600] = fx[760 * 1600:1685 * 1600]
fx2[(766 + 925 + 28) * 1600:] = fx[1685 * 1600:]
outdir = H + '/unit4-ravi-v2/work/audio/'
sf.write(outdir + 'u4-v2-voice.wav', voice, 48000, subtype='PCM_24')
sf.write(outdir + 'u4-v2-effects.wav', fx2, 48000, subtype='PCM_24')
sf.write(outdir + 'u4-v2-voice-effects.wav', voice + fx2, 48000, subtype='PCM_24')
log = dict(frames=FR, pauses_original_numbering=[[318, 10], [655, -27], [760, 8], [769, 6], [1160, 9],
                                                  [1272, -9], [1272, -8], [1514, 17], [1685, 28], [1785, 20]],
           new_pauses='item23 +6 after v1 frame 760 (orig 769); item22 +28 in B047 silence (orig 1685)',
           takes=placed, split='B047 at take frame 45 (silence 36-54), +28 f silence',
           peak_voice=float(abs(voice).max()), peak_voice_effects=float(abs(voice + fx2).max()))
json.dump(log, open(outdir + 'u4-v2.json', 'w'), indent=1)
print(json.dumps(log, indent=1))
