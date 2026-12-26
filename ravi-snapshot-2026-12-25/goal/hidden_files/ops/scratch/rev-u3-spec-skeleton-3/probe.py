"""REV-U3-SPEC-SKELETON-3 probe: sound.json mix keys that are real kit/audio.build_unit_audio parameters
but absent from consumers.AUDIO_MAP (hand-written 7 of the signature's params)."""
import sys, copy, glob, os, inspect
SPEC = os.path.expanduser('~/workspace/projects/section-zero-blender/unit3-build/spec')
KIT = os.path.expanduser('~/workspace/projects/section-zero-blender/kit')
sys.path[:0] = [SPEC, KIT]
import check_skeleton as C, consumers
import audio
sig = [p for p in inspect.signature(audio.build_unit_audio).parameters]
mapped = set(consumers.AUDIO_MAP.values())
print('signature params', sig); print('unmapped', [p for p in sig if p not in mapped])
base = C.load(); u2 = [os.path.basename(p) for p in glob.glob(os.path.join(SPEC, '../../unit2-build/spec/*.json'))]
holes = 0
for name, key, val in [('pauses = plan.json pause map (takes from v6 dump already retimed -> voice shifted twice)', 'pauses', [[420, -9], [855, -12]]),
                       ('gain_env added (bed already carries ducking envelope -> double duck)', 'gain_env', [[0, 0.06]]),
                       ('env_unit frame', 'env_unit', 'frame')]:
    s = copy.deepcopy(base); s['sound.json']['mix'][key] = val
    b = C.check(s, u2); holes += not b
    print('CAUGHT' if b else 'HOLE  ', name)
print('RESULT:', 'no hole' if not holes else f'{holes} holes')
