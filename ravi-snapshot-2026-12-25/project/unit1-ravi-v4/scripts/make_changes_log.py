"""Build changes-log.csv / .md from apply, render, verify logs."""
import json, csv, re
ap = {s['id'].split(' ')[0]: s for s in json.load(open('logs/apply_v4.json'))['steps']}
att = json.load(open('logs/render-attribution.json'))
ver = json.load(open('logs/verify.json'))
SPF = float(open('logs/sec_per_frame.txt').read())
WHO = {'A': lambda k: 'B001' in k or 'B002' in k or 'B003' in k, 'B1': lambda k: False}
RANGES = {'A1': [(72, 91)], 'A2': [(92, 113)], 'B1': [(196, 236)], 'A3': [(237, 263)], 'A4': [(354, 374)],
          'B2': [(421, 438)], 'P': [(500, 700), (1060, 1200)], 'B5': [(701, 722)], 'B6': [(770, 820)],
          'B3': [(821, 830)], 'B4': [(1020, 1059)]}
RENDERED = json.load(open('work/plan.json'))['render']
def frames_for(cid):
    return sum(1 for f in RENDERED for a, b in RANGES[cid] if a <= f <= b)
assert sum(frames_for(c) for c in RANGES) == len(RENDERED), 'every rendered frame is assigned to exactly one change'
rows = []
TITLE = {
 'A1': 'WORDS comes out of the open dictionary', 'A2': 'NUMBERS pops out of the CRT screen',
 'A3': 'ENGLISH comes out of the open dictionary', 'A4': '"1, 2, 3..." pops out of the CRT screen',
 'B1': 'NUMBERS leaves before the page turn (195-210)', 'B2': 'Curly arrow held 1.5 s longer',
 'B3': 'Next-step dot lands on "next"', 'B4': 'Window daylight pulse removed',
 'B5': 'Faint orange ring glow removed', 'B6': 'Invisible WORDS dim/return removed',
 'P': 'Pauses set to researched values (+3.53 s)'}
for cid in TITLE:
    s = ap[cid]
    nfr = frames_for(cid)
    vcases = [c for c in ver['cases'] if c['id'] == cid]
    vs = round(s['verify_s'] + sum(c['verify_s'] for c in vcases), 2)
    ok = s['ok'] and all(c['change_inside_allowed_region'] for c in vcases)
    rows.append(dict(id=cid, change=TITLE[cid], edit_s=round(s['apply_s'], 2), render_frames=nfr,
                     render_s=round(nfr * SPF), verify_s=vs, result='PASS' if ok else 'FAIL',
                     evidence='; '.join(c['still'] for c in vcases) or 'logs/apply_v4.json'))
with open('changes-log.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(json.dumps(rows, indent=1))
