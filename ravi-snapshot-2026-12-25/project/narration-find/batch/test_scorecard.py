#!/home/hatch/workspace/tools/audioenv/bin/python
"""test_scorecard.py — known-good vs known-bad check for scorecard.py (offline, free).

Known-good: the 6 real Hadi-clone multi-sentence takes (R-*) and the 2 joined
Unit 4 locked-beat strips (S-u04-g*) that split.py already passed.
Known-bad : a 1.15x tempo copy (pitch kept) of one take, split times scaled; R2 pace must FAIL.
Writes test-scorecard/ (scorecard JSON + table) beside this file.
"""
import json, os, re, subprocess, sys, glob
HERE = os.path.dirname(os.path.abspath(__file__))
FAL = os.path.join(HERE, '..', 'fal-urls')
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
OUT = os.path.join(HERE, 'test-scorecard'); os.makedirs(OUT, exist_ok=True)
PY = sys.executable; SC = os.path.join(HERE, 'scorecard.py')

def sents(t):
    return [s.strip() for s in re.split(r'(?<=[.?!])\s+', t.strip()) if s.strip()]

raw = dict(json.load(open(os.path.join(HERE, 'raw-multisentence.json'))))
cases = []
for d in sorted(glob.glob(os.path.join(HERE, 'test', 'R-*'))):
    rid = os.path.basename(d); short = rid[2:]
    take = [f for f in raw if f.startswith(short)][0]
    req = {'request': rid, 'beats': [{'beat': f's{i}', 'text': s} for i, s in enumerate(sents(raw[take]))]}
    rj = os.path.join(OUT, rid + '-request.json'); json.dump(req, open(rj, 'w'), indent=1)
    cases.append((rid, os.path.join(FAL, take), rj, os.path.join(d, rid + '-split.json')))

tr = open(ROOT + '/work/cut16/Guide/Transcript.md').read()
txt = {}
for m in re.finditer(r'\*\*[\d:.]+ · (B[\d.]+)\*\*\s*\n(.+)', tr):
    txt.setdefault(m.group(1), []).append(m.group(2).strip())
for g in ('S-u04-g0', 'S-u04-g1'):
    sp = os.path.join(HERE, 'test', g, g + '-split.json')
    s = json.load(open(sp))
    req = {'request': g, 'beats': [{'beat': b['beat'], 'text': txt[b['beat']][0]} for b in s['beats']]}
    rj = os.path.join(OUT, g + '-request.json'); json.dump(req, open(rj, 'w'), indent=1)
    cases.append((g, os.path.join(HERE, 'test', g + '.wav'), rj, sp))

# known-bad: 1.15x faster, same pitch
src = cases[1]
fast = os.path.join(OUT, src[0] + '-fast115.wav')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src[1], '-filter:a', 'atempo=1.15', fast], check=True)
s = json.load(open(src[3]))
for b in s['beats']:
    b['start'] = round(b['start'] / 1.15, 3); b['end'] = round(b['end'] / 1.15, 3)
for c in s['cuts']:
    c['t'] = round(c['t'] / 1.15, 3); c['gap'] = round(c['gap'] / 1.15, 3)
fsp = os.path.join(OUT, src[0] + '-fast115-split.json'); json.dump(s, open(fsp, 'w'), indent=1)

results = {}
for name, wav, rj, sp in cases + [(src[0] + '-FAST115', fast, src[2], fsp)]:
    p = subprocess.run([PY, SC, '--take', wav, '--request', rj, '--split', sp, '--name', name,
                        '--json', os.path.join(OUT, name + '.json')], capture_output=True, text=True)
    r = json.load(open(os.path.join(OUT, name + '.json')))['ranked'][0]
    results[name] = r
    print(f"{name:16s} {r['duration_s']:6.2f}s pace {r['pace']:.2f} F0 {r['median_f0']} "
          + ' '.join(f"{k.split('_')[1]}={v[0]}" for k, v in r['rules'].items()) + f"  -> {r['verdict']}")
    for k, v in r['rules'].items():
        if v[0] != 'PASS': print('     ', k, v[1])
json.dump(results, open(os.path.join(OUT, 'results.json'), 'w'), indent=1)
bad = results[src[0] + '-FAST115']
print('\nKNOWN-BAD pace check:', 'caught (R2 FAIL)' if bad['rules']['R2_pace'][0] == 'FAIL' else 'MISSED')
