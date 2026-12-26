import sys, copy, os
SPEC = os.path.expanduser('~/workspace/projects/section-zero-blender/unit3-build/spec')
sys.path.insert(0, SPEC); os.chdir(SPEC)
import check_skeleton as C, consumers as K
base = C.load()
def run(name, mut, expect_refuse=True):
    s = copy.deepcopy(base); m = s['sound.json']['mix']; mut(m, s)
    try: probs = C.check(s) if 'spec' in C.check.__code__.co_varnames[:1] else None
    except TypeError: probs = None
    if probs is None:
        probs = C.consumer_problems(s) + C.audio_problems(s) + C.provenance_problems(s) if hasattr(C,'provenance_problems') else C.audio_problems(s)
    probs = list(probs or [])
    ok = bool(probs) == expect_refuse
    print(('OK   ' if ok else 'HOLE ') + name, '|', (probs[0][:140] if probs else 'no problems'))
    return ok
print('check signature:', C.check.__code__.co_varnames[:C.check.__code__.co_argcount])
res = []
res.append(run('control (live)', lambda m,s: None, False))
res.append(run('takes removed (required positional)', lambda m,s: m.pop('takes')))
res.append(run('frames removed', lambda m,s: m.pop('frames')))
res.append(run('score removed', lambda m,s: m.pop('score')))
res.append(run('shutter twice', lambda m,s: m['shutter'].append(list(m['shutter'][0]))))
res.append(run('shutter empty', lambda m,s: m.__setitem__('shutter', [])))
res.append(run('score_offset 1600', lambda m,s: m.__setitem__('score_offset', 1600)))
res.append(run('score_offset removed (default 0 equals pin)', lambda m,s: m.pop('score_offset'), True))
res.append(run('end_fade TODO replaced by guess 10', lambda m,s: m.__setitem__('end_fade', 10)))
res.append(run('gain TODO replaced by 0.5', lambda m,s: m.__setitem__('gain', 0.5)))
res.append(run('gain_env None present', lambda m,s: m.__setitem__('gain_env', None)))
res.append(run('Pauses (case) present', lambda m,s: m.__setitem__('Pauses', [[1,2]])))
res.append(run('pauses as string "[]"', lambda m,s: m.__setitem__('pauses', '[]')))
res.append(run('effects key (param name) alongside shutter', lambda m,s: m.__setitem__('effects', [['x.wav', 0]])))
res.append(run('mix not dict', lambda m,s: s['sound.json'].__setitem__('mix', [])))
res.append(run('takes pre-retime strips.json path literal', lambda m,s: m.__setitem__('takes', '/home/hatch/workspace/projects/section-zero-blender/unit1-final/work/snd/03/strips.json')))
# signature growth
p = K.audio_signature()
for extra in ('kwargs', 'duck'):
    b = C.audio_problems(base, None, p + [extra]); print(('OK   ' if any(repr(extra) in x for x in b) else 'HOLE ') + f'signature gains {extra}', '|', b[:1])
print('signature', p)
print(sum(res), '/', len(res))
