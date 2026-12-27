"""U6 GEN chunk plan: the existing draft/CHUNKS.json Unit 6 bounds (v5g basis, on beat boundaries) carried to GEN through
map B (retime.json), each checked 15-30 s and checked that its first frame lies in voice silence (-50 dBFS) on v5g.
Run (cwd PROJ): render-slot/cpulock --job U6-GEN-INPUTS -- nice -n 15 ~/workspace/tools/audioenv/bin/python3 work/u6-gen-inputs/chunks.py
"""
import json, os, sys
import numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, '..', '..'))
src = json.load(open(os.path.join(PROJ, 'draft/CHUNKS.json')))
rt = json.load(open(os.path.join(HERE, 'retime.json')))
cuts = rt['map_B']['cuts']; inserts = rt['map_B'].get('inserts', []); GEN = rt['map_B']['gen']


def b(f):
    out = f
    for c in cuts:
        a, z = c['remove']
        if a <= f <= z: return b(z + 1)
        if f > z: out -= c['frames']
    for c in inserts:
        if f > c['insert_after']: out += c['frames']
    return out


def find_u6(o):
    if isinstance(o, dict):
        if str(o.get('chunk', '')).startswith('U6-C'): yield o
        for v in o.values(): yield from find_u6(v)
    elif isinstance(o, list):
        for v in o: yield from find_u6(v)


ch = sorted({c['chunk']: c for c in find_u6(src)}.values(), key=lambda c: c['chunk'])
if len(ch) != 4: print('REFUSE: expected 4 U6 chunks, got', len(ch)); sys.exit(2)
v, sr = sf.read(os.path.join(PROJ, 'unit6-ravi-v2/music/qa/u6-voice-moved.wav'))
v = v.mean(1) if v.ndim > 1 else v
spf = sr // 30
db = 20 * np.log10(np.sqrt((v[:2346 * spf].reshape(2346, spf) ** 2).mean(1) + 1e-20))
out, ok = [], True
for c in ch:
    f0, f1 = c['frame_start'], c['frame_end']
    g0, g1 = b(f0), b(f1)
    if c is ch[-1]: g1 = GEN
    secs = (g1 - g0 + 1) / 30
    silent = bool(db[f0 - 1] < -50) if f0 > 1 else True
    good = 15 <= secs <= 30 and silent
    ok &= good
    out.append(dict(id=c['chunk'], v5g=[f0, f1], gen=[g0, g1], seconds=round(secs, 2), starts_in_silence=silent,
                    beats=c.get('beats'), cuts_inside=[x['remove'] for x in cuts if f0 <= x['remove'][0] <= f1],
                    inserts_inside=[x['insert_after'] for x in inserts if f0 <= x['insert_after'] < f1]))
    print('%s v5g f%d-%d -> GEN f%d-%d %.2f s, start in voice silence %s, cuts inside %s, beats %s -> %s' % (
        c['chunk'], f0, f1, g0, g1, secs, silent, out[-1]['cuts_inside'], c.get('beats'), 'OK' if good else 'FAIL'))
cont = all(out[i]['gen'][1] + 1 == out[i + 1]['gen'][0] for i in range(len(out) - 1)) and out[0]['gen'][0] == 1 and out[-1]['gen'][1] == GEN
print('CONTIGUOUS 1-%d' % GEN, cont)
json.dump(dict(gen_length=GEN, chunks=out, unit7_start_pose='GEN frame %d' % GEN), open(os.path.join(HERE, 'chunks.json'), 'w'), indent=1)
print('CHUNKS OK' if ok and cont else 'CHUNKS FAIL'); sys.exit(0 if ok and cont else 1)
