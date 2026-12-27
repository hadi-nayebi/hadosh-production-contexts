"""Cut the locked B047 take into the two halves the Unit 4 v2 mix placed (unit4-ravi-v2/scripts/build_audio_u4v2.py:
B047 split in its silence at take frame 45 = sample 72,000, second half placed +45+28 frames later). kit/audio takes
whole files, so the halves become files once: exact sample copy, same subtype, nothing resampled or faded.
Proof printed: a + b concatenated equals the source sample for sample; the cut sits in silence (|x| max around it).
Run: ~/workspace/tools/audioenv/bin/python unit4-build/split_b047.py
"""
import os
import numpy as np
import soundfile as sf

H = os.path.expanduser('~/workspace/projects/section-zero-blender')
SRC = H + '/unit1-final/work/snd/04/B047.wav'
OUT = H + '/unit4-build/audio/takes/'
CUT = 45 * 1600
info = sf.info(SRC)
assert info.samplerate == 48000, info
x, r = sf.read(SRC, dtype='int32', always_2d=True)
a, b = x[:CUT], x[CUT:]
os.makedirs(OUT, exist_ok=True)
sf.write(OUT + 'B047-a.wav', a, r, subtype=info.subtype)
sf.write(OUT + 'B047-b.wav', b, r, subtype=info.subtype)
ra, _ = sf.read(OUT + 'B047-a.wav', dtype='int32', always_2d=True)
rb, _ = sf.read(OUT + 'B047-b.wav', dtype='int32', always_2d=True)
assert np.array_equal(np.concatenate([ra, rb]), x), 'halves do not rebuild the take'
win = np.abs(x[CUT - 4800:CUT + 4800]).max() / float(2 ** 31)
print('SPLIT OK', info.subtype, len(x), '->', len(ra), '+', len(rb), 'peak within +-0.1 s of cut %.5f' % win)
