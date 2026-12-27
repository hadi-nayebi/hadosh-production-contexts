"""U5-AUDIO self-probes: hostile retime inputs must refuse by name (nothing written); insert outside its silence
refuses; music level blocks on the built bed. Run from PROJ:
~/workspace/tools/audioenv/bin/python3 work/u5-audio/probes.py > work/u5-audio/probes.log"""
import copy, json, os, sys, tempfile
import numpy as np, soundfile as sf
P = os.path.expanduser('~/workspace/projects/section-zero-blender/')
sys.path.insert(0, P + 'unit5-build')
import build_u5_audio as B
good = json.load(open(B.RETIME)); res = []
def probe(name, payload, raw=None):
    fd, p = tempfile.mkstemp(suffix='.json', dir='/tmp'); os.close(fd)
    with open(p, 'w') as f: f.write(raw if raw is not None else json.dumps(payload))
    B.RETIME = p
    try:
        B.load_retime(); out = 'ACCEPTED'
    except SystemExit as e:
        out = str(e)
    except Exception as e:
        out = 'CRASH %s: %s' % (type(e).__name__, e)
    os.remove(p); ok = out.startswith('REFUSED'); res.append(ok)
    print('%-34s %s  %s' % (name, 'refused' if ok else 'NOT REFUSED', out[:110]))
def m(f):
    d = copy.deepcopy(good); f(d); return d
probe('missing file', None, raw=None) if False else None
B.RETIME = '/tmp/does-not-exist-u5.json'
try: B.load_retime(); r = 'ACCEPTED'
except SystemExit as e: r = str(e)
res.append(r.startswith('REFUSED')); print('%-34s %s  %s' % ('missing file', 'refused' if res[-1] else 'NOT REFUSED', r[:110]))
probe('malformed JSON', None, raw='{"edits": [')
probe('empty object', {})
probe('container not object', [])
probe('edits empty', m(lambda d: d.update(edits=[])))
probe('edits falsy shape {}', m(lambda d: d.update(edits={})))
probe('edit bool delta', m(lambda d: d['edits'].__setitem__(0, [60, True])))
probe('edit NaN delta', None, raw=json.dumps(good).replace('[60, 31]', '[60, NaN]').replace('[\n   60,\n   31\n  ]', '[60, NaN]'))
probe('edit huge int', m(lambda d: d['edits'].__setitem__(0, [60, 10 ** 400])))
probe('edit unhashable', m(lambda d: d['edits'].__setitem__(0, [[60], 31])))
probe('edit negative (trim)', m(lambda d: d['edits'].__setitem__(0, [60, -31])))
probe('edit past end', m(lambda d: d['edits'].__setitem__(0, [3236, 31])))
probe('duplicate edit frame', m(lambda d: d['edits'].append([60, 31])))
probe('padded edit', m(lambda d: d['edits'].__setitem__(0, [60, 31, 0])))
probe('edit without pause row', m(lambda d: d['edits'].__setitem__(0, [61, 31])))
probe('delta != row delta', m(lambda d: [d['edits'].__setitem__(0, [60, 30]), d.update(total_new=d['total_new'] - 1)]))
probe('total_new wrong', m(lambda d: d.update(total_new=3381)))
probe('basis wrong', m(lambda d: d.update(basis='v7B 3236 f')))
probe('pause row not object', m(lambda d: d['pauses'].__setitem__(0, 'x')))
# insert outside its silence
B.RETIME = P + 'work/u5-gen-inputs/retime.json'
src = B.rd(B.VOICE); d, E = B.load_retime(); rows = {r['edit_at']: dict(r) for r in d['pauses'] if r.get('edit_at')}
rows[60]['first'], rows[60]['last'] = 61, 68
try: B.build_voice(src, [[60, 31]], rows); r = 'ACCEPTED'
except SystemExit as e: r = str(e)
res.append(r.startswith('REFUSED')); print('%-34s %s  %s' % ('insert outside silence', 'refused' if res[-1] else 'NOT REFUSED', r[:110]))
# built bed: music level every 0.5 s (PLAN.md check: no stretch >= 1 s below -55 dB)
bed = sf.read(P + 'unit5-build/audio/u5-gen-music-bed.wav', dtype='float64')[0]
H = 24000; lv = np.array([20 * np.log10(np.sqrt((bed[i:i + H] ** 2).mean()) + 1e-12) for i in range(0, len(bed) - H + 1, H)])
low = lv < -55; run = best = 0
for x in low: run = run + 1 if x else 0; best = max(best, run)
print('bed 0.5s blocks', len(lv), 'min_dB', round(float(lv.min()), 1), 'blocks_below_-55', int(low.sum()), 'longest_run_blocks', best)
res.append(best < 2)
print('probes', sum(res), 'of', len(res), 'PASS' if all(res) else 'FAIL')
