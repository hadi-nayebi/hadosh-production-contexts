# Scratch scenes for the m-muse-006 ear check. Never touches the live scene: loads the joined v23 film
# read-only from pipeline/wt, writes self-contained copies here with absolute asset paths.
import json, pathlib, sys, copy, math
W = pathlib.Path.home()/'workspace/section-zero/polish/pipeline/wt/system'
sys.path.insert(0, str(W/'capture'))
import scene_include
root = W/'scenes/section-zero-b001-035.final.json'
base = scene_include.load(root)
for k, v in base.get('assets', {}).items():
    if isinstance(v, dict) and v.get('src') and not v['src'].startswith('/'):
        v['src'] = str((root.parent / v['src'].split('?')[0]).resolve())
here = pathlib.Path(__file__).resolve().parent
def clips(s):
    out = []
    def walk(o):
        if isinstance(o, dict):
            if 'asset' in o and 'time' in o and isinstance(o['time'], list): out.append(o)
            for x in o.values(): walk(x)
        elif isinstance(o, list):
            for x in o: walk(x)
    walk(s.get('audio', s)); walk(s.get('audio_runs', {}))
    return out
def find(s, cid):
    seen = {id(c): c for c in clips(s)}
    r = [c for c in seen.values() if c.get('id') == cid]
    assert len(r) == 1, (cid, len(r)); return r[0]
def add_asset(s, key, f):
    s['assets'][key] = {'src': str((here/f).resolve()), 'note': 'scratch ear-check, m-muse-006 take'}
json.dump(base, open(here/'scene_old.json', 'w'))
g = lambda target, file_lufs: round(10 ** ((target - file_lufs) / 20), 4)
# B015: end voice-15 at silence midpoint, add B015-02 with speech onset 79.232 (plan step 3)
s = copy.deepcopy(base); add_asset(s, 'B015-02_twice', 'B015-02_voice.wav')
v = find(s, 'voice-15'); v['time'][1] = 78.902; v['fadeOut'] = 0.02; v['fadeCurve'] = 'linear'
nv = {'id': 'voice-15b', 'asset': 'B015-02_twice', 'time': [79.232 - 0.248, 79.232 - 0.248 + 3.04],
      'gain': g(-20.0 + 20*math.log10(0.8759), -18.9), 'fadeIn': 0.01, 'fadeOut': 0.02, 'fadeCurve': 'linear'}
lst = [c for c in [s['audio_runs']] ] if 'audio_runs' in s else None
# put the new clip in the same list as voice-15
def parent_list(o, target):
    if isinstance(o, list):
        if any(x is target for x in o): return o
        for x in o:
            r = parent_list(x, target)
            if r is not None: return r
    elif isinstance(o, dict):
        for x in o.values():
            r = parent_list(x, target)
            if r is not None: return r
pl = parent_list(s, v); pl.insert(pl.index(v) + 1, nv)
json.dump(s, open(here/'scene_new_B015.json', 'w')); print('B015 gain', nv['gain'])
# B027: replace take, speech onset 168.22; preview-only: shift every voice clip starting >=171.9 by +1.6 s (plan §3 Δ)
s = copy.deepcopy(base); add_asset(s, 'B027_v2', 'B027_voice.wav')
v = find(s, 'voice-027'); v['asset'] = 'B027_v2'; v['time'] = [168.22 - 0.234, 168.22 - 0.234 + 4.8]
v['gain'] = g(-19.8 + 20*math.log10(0.8534), -18.9); v['fadeIn'] = 0.01; v['fadeOut'] = 0.02; v['fadeCurve'] = 'linear'
for c in {id(c): c for c in clips(s)}.values():
    if c is not v and c['time'][0] >= 171.9 and c['time'][0] < 240:
        c['time'] = [c['time'][0] + 1.6, c['time'][1] + 1.6]
        if 'gainKeys' in c: c['gainKeys'] = [[t + 1.6, x] for t, x in c['gainKeys']]
json.dump(s, open(here/'scene_new_B027.json', 'w')); print('B027 gain', v['gain'])
# B030: replace take-30, speech onset 188.665, gain to -21.3 LUFS (plan step 5)
s = copy.deepcopy(base); add_asset(s, 'B030_v2', 'B030_voice.wav')
v = find(s, 'take-30'); v['asset'] = 'B030_v2'; v['time'] = [188.665 - 0.353, 188.665 - 0.353 + 5.64]
v['sourceStart'] = 0; v['gain'] = g(-21.3, -17.8)
json.dump(s, open(here/'scene_new_B030.json', 'w')); print('B030 gain', v['gain'])
