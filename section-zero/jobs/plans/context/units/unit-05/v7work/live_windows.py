"""v7: every panel's beat-local window on the LIVE clock (CLOCK_TABLE_v2 / groundtruth/live_clock_v2.json).
v5 panels: their balloon words located in the live take's ASR word times (start of first word - 0.15 s, end of last word + 0.25 s).
TARGET panels: the window of the v5 panel they share a v6f slot with, or an explicit locked phrase. Output v7work/live_windows.json"""
import json, re, os
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = {r['beat']: r for r in json.load(open(os.path.join(H, 'groundtruth', 'live_clock_v2.json')))}
D = json.load(open(os.path.join(H, 'desc_v6f.json'))); MD = open(os.path.join(H, 'VISUAL_NARRATION_v6f.md'), encoding='utf-8').read()
old = {int(m.group(1)): (m.group(2), float(m.group(3)), float(m.group(4) or m.group(3))) for m in re.finditer(r'(?m)^## P(\d+) — (B[\d.]+)(?:→B[\d.]+)? ([\d.]+)(?:–([\d.]+))? s', MD)}
norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
def find(beat, phrase):
    r = R[beat]; W = r['words']; ph = [norm(x) for x in phrase.replace('-', ' ').split() if norm(x)]
    ws = [norm(w['w'].replace('-', '')) for w in W]
    for i in range(len(ws)):
        j = 0; k = i
        while k < len(ws) and j < len(ph):
            if ws[k] == '' : k += 1; continue
            if ws[k] != ph[j]:
                if ph[j] in ('three', 'dimensional') and ws[k] in ('three', 'dimensional'): pass
                else: break
            j += 1; k += 1
        if j == len(ph): return round(max(0, W[i]['t0'] - r['start'] - 0.15), 1), round(min(r['end'] - r['start'], W[k - 1]['t1'] - r['start'] + 0.25), 1)
    raise ValueError(f'{beat}: phrase not found: {phrase}')
EXPL = {   # new / re-timed TARGET panels: (beat, locked phrase)
    104: ('B049', 'Remember this photograph'), 108: ('B050', 'Then we gave speed its own axis That third number lifted some arrows above the plane and sent others below it'),
    122: ('B052', 'What they share needs one more direction perpendicular to all three'), 124: ('B052', 'In the workshop there was no room for it In here there is'),
    126: ('B054', 'On the tray those tips looked far apart as if each boat pointed its own way They\'ve been pointing the same way all along'),
    134: ('B055', 'This middle arrow is their average'), 135: ('B055', 'Still you can guess what it means What makes a boat a boat Hold on to that word We\'ll come back to it')}
out = {}
for p in D['panels']:
    n = int(p['panel']); b = p['beat']
    if p.get('balloon_text') and b != 'B048':
        out[n] = (b,) + find(b, ' '.join(p['balloon_text']))
for p in D['panels']:
    n = int(p['panel']); b = p['beat']
    if n in out: continue
    if b == 'B048': out[n] = ('B048', 0.0, round(R['B048']['end'] - R['B048']['start'], 1)); continue
    if b == 'B049.1': out[n] = (b, 0.0, 1.2) if n in (103, 5) else (b, 1.2, 2.5); continue
    twin = [m for m, w in old.items() if m < 100 and w == old.get(n) and m in out]
    if twin: out[n] = out[twin[0]]
for n, (b, ph) in EXPL.items(): out[n] = (b,) + find(b, ph)
json.dump({str(k): v for k, v in out.items()}, open(os.path.join(H, 'v7work', 'live_windows.json'), 'w'), indent=0)
miss = [int(p['panel']) for p in D['panels'] if int(p['panel']) not in out]
for n in sorted(out): print(n, out[n], 'v6f', old.get(n))
print('missing', miss)
