"""U4-C3-ROWS shared readers. Values from Blender-evaluated v3 dump + take WAVs + live spec (read-only).
Merge semantics = work/u4-c2-rows/c2lib.apply (reviewed). Never writes spec/."""
import copy, json, os, sys
import numpy as np
PROJ = os.path.expanduser('~/workspace/projects/section-zero-blender')
U4 = os.path.join(PROJ, 'unit4-build'); SPEC = os.path.join(U4, 'spec')
C3 = (1299, 1962)
sys.path.insert(0, os.path.join(PROJ, 'kit'))
sys.path.insert(0, os.path.join(PROJ, 'work/u4-c1-rows-a'))
sys.path.insert(0, os.path.join(PROJ, 'work/u4-c2-rows'))
import sparse_keys as S
import rows_a_lib as RA
import c2lib
import chunk_scope as CS

class Refused(Exception): pass

def J(p):
    if not os.path.exists(p): raise Refused('missing input: %s' % p)
    try: return json.load(open(p))
    except ValueError as e: raise Refused('malformed JSON: %s (%s)' % (p, e))

def spec(name): return J(os.path.join(SPEC, name))

def word_frames():
    """B045/B046 via rows_a_lib (single takes). B047 is split (B047-a f1639, B047-b f1712,
    split_b047.py cut at take frame 45): map each half from the locked word list + take onsets."""
    wf = RA.word_frames(('B045', 'B046'))
    wd = J(RA.WORDS); beat = [b for b in wd['beats'] if b['id'] == 'B047'][0]
    sound = spec('sound.json')['mix']['takes']
    starts = {os.path.basename(p): s for p, s in sound}
    a_start, b_start = starts['B047-a.wav'], starts['B047-b.wav']
    ea = RA.take_env(os.path.join(U4, 'audio/takes/B047-a.wav'))
    eb = RA.take_env(os.path.join(U4, 'audio/takes/B047-b.wav'))
    on_a, on_b = RA.onsets(ea), RA.onsets(eb)
    if on_a != [3] or on_b != [10]: raise Refused('B047 onsets %s %s' % (on_a, on_b))
    # original take start S: first word 'Where' (locked list) at onset 3 of half a
    S0 = beat['words'][0][0] - on_a[0]
    words = []
    for f, w in beat['words']:
        rel = f - S0
        words.append(((a_start + rel) if rel < 45 else (b_start + (rel - 45)), w))
    above_a = [i for i, x in enumerate(ea) if x > -40]
    wf['B047'] = dict(take_start=a_start, words=words, speech_end_a=a_start + above_a[-1],
                      onset_b=b_start + on_b[0])
    return wf

def word(wf, beat, w): return RA.word(wf, beat, w)

def dump_spans():
    m = J(os.path.join(U4, 'dump/v3.json')); keys = m['keys']; n, K = 1962, len(keys)
    pres = np.fromfile(os.path.join(U4, 'dump/v3.pres.u8'), dtype=np.uint8).reshape(n, K)
    mw = np.memmap(os.path.join(U4, 'dump/v3.mw.f32'), dtype='<f4', mode='r').reshape(n, K, 3, 4)
    out = CS.spans_from_arrays(keys, pres, np.asarray(mw), 'v3', m, late_unknown_from=1865)
    return m, out

def eval_keys(keys, f): return S.eval_fcurve(keys, f, 'CONSTANT')

def channel(specs, target, owner, path, index):
    coll = specs[target]['channels'] if target == 'anim.json' else specs[target]['params']
    hits = [c for c in coll if c['owner'] == owner and c['path'] == path and c['index'] == index]
    if len(hits) != 1: raise Refused('channel %s %s %s hits %d' % (owner, path, index, len(hits)))
    return hits[0]

def shift_key(k, dframe, value=None):
    k = copy.deepcopy(k)
    for f in ('co', 'hl', 'hr'): k[f][0] += dframe
    if value is not None:
        k['co'][1] = value; k['hl'][1] = value; k['hr'][1] = value
    return k

def key_at(template, frame, value):
    k = copy.deepcopy(template); d = frame - k['co'][0]
    for f in ('co', 'hl', 'hr'): k[f][0] += d; k[f][1] = value
    return k
