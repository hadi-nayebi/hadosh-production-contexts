"""Unit 3 · Ravi v2 sound (J7b). Music = clean-music/units/u3-clean-bed.wav: ONE continuous run of the clean recording
workshop-score (in-point 95.446 s), volume-only envelope, 1 s equal-power crossfade in from Unit 2's run in the first
second (clean-music/PLAN.md). No sound effect in the music. Shutter = clean original sample x 0.346 (the Cut 13 gain)
as its own effect, placed with the Cut 13 flash-to-sample relation (+4,843 samples after flash start) on the moved
flash (W5: flash start orig 2970 -> 2984; output frame 2964). Voice: v1's 17 whole takes, same pause remap."""
import sys, os, json, numpy as np, soundfile as sf
H = os.path.expanduser('~/workspace/projects/section-zero-blender'); sys.path.insert(0, H + '/kit')
import audio as KA, timing as KT
PAUSES = [(420, -9), (855, -12), (1098, 11), (1648, -10), (3235, -8), (3480, -16), (4070, -17)]
W = KT.remap_fn(PAUSES); FR = 4084
v1 = json.load(open(H + '/unit3-ravi-v1/work/audio/u3-v1.json'))
takes = [(t['take'], t['old']) for t in v1['takes']]
FLASH_ORIG = 2984; REL = 4843          # Cut 13: sample 4,755,243 - (2970-1)*1600
SH = (W(FLASH_ORIG) - 1) * KA.SPF + REL
s, r = sf.read(H + '/clean-music/shutter-clean-original.wav', dtype='float64')
fx = H + '/unit3-ravi-v2/work/audio/shutter-x0346.wav'; sf.write(fx, s * 0.346, r, subtype='DOUBLE')
OUT = H + '/unit3-ravi-v2/work/audio/u3-v2.wav'
log = KA.build_unit_audio(H + '/clean-music/units/u3-clean-bed.wav', takes, FR, OUT, pauses=PAUSES, score_offset=0, gain=1.0,
                          effects=[(fx, SH)])
log['shutter'] = dict(flash_start_orig=FLASH_ORIG, flash_start_out=W(FLASH_ORIG), sample=SH, frame=1 + SH / KA.SPF)
log['bed_copy'] = KA.verify_music_run(OUT.replace('.wav', '-music-bed.wav'), H + '/clean-music/units/u3-clean-bed.wav', fade=0, tol=2 ** -23)
log['loudness'] = KA.loudness(OUT); log['clicks'] = KA.clicks(OUT)
json.dump(log, open(OUT.replace('.wav', '.json'), 'w'), indent=1)
print(json.dumps({k: log[k] for k in ('shutter', 'bed_copy', 'loudness', 'clicks', 'peak', 'covers_unit')}))
