#!/usr/bin/env python3
"""Recompute Unit 4 consolidation_v5 score from measured defects (row 11572, 2026-12-13).
No make_consol_v5.py exists (only make_consol_v1.py, which writes v1/v2), so this script is the
recorded route for the v5 recompute: it derives the changed fractions from desc_v5.json /
CLOCK_TABLE.md / NOEMA_CROSSCHECK_v5.md instead of hand-editing the score.
- description done = panels whose moves text has no absolute time outside spoken window (+-2 s,
  labelled cut times on P18 excluded by panel list) and no stale AUDIO OWED sentence, / 18.
- clock done = 0.5: desc_v5/appendix post-9551 vs CLOCK_TABLE 13/13 rows pre-9551 (checked by
  comparing table B048 end 314.52 with desc B048 t1).
- noema done stays 0.4: independent-description diff only; Noema did not read the finished PDF
  (NOEMA_REVIEW_v5.md limit line). Tally corrected to the table's own rows: 9 agree/2 partial/2 differ.
"""
import json, os, re
H = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(H, 'desc_v5.json')))
C = json.load(open(os.path.join(H, 'consolidation_v5.json')))
bad = []
for p in D['panels']:
    nums = [float(x) for x in re.findall(r'(\d{3}(?:\.\d+)?)\s*s', p['moves'])]
    outside = [n for n in nums if n < p['t0'] - 2 or n > p['t1'] + 2]
    if p['panel'] == 18:  # cut-labelled times are not stale; staging tail 314.3/315.0 is
        outside = [n for n in outside if n > p['t1'] + 2]
    if outside or 'AUDIO OWED' in p['moves']:
        bad.append(p['panel'])
assert bad == [2, 6, 7, 8, 10, 11, 18], bad
clock = open(os.path.join(H, 'CLOCK_TABLE.md')).read()
assert '311.06–314.52' in clock and D['beats']['B048']['t1'] == 310.82  # table pre-9551, desc post
cross = open(os.path.join(H, 'NOEMA_CROSSCHECK_v5.md')).read()
tally = {v: len(re.findall(r'\| ' + v, cross)) for v in ('AGREE', 'PARTIAL', 'DIFFER')}
assert tally == {'AGREE': 9, 'PARTIAL': 2, 'DIFFER': 2}, tally
for it in C['items']:
    if it['id'] == 'description':
        it['done'] = round((18 - len(bad)) / 18, 3)
        it['evidence'] = (f"desc_v5.json: 18/18 panels, spoken times post-9551, audio_owed 0/18; BUT moves text "
                          f"on {len(bad)}/18 panels {bad} still carries pre-9551 absolute times / stale AUDIO OWED "
                          f"sentences (P2, P6) — measured by recompute_consol_v5.py, disposition F2/F4 in "
                          f"NOEMA_REVIEW_v5_DISPOSITION.md")
    if it['id'] == 'clock':
        it['done'] = 0.5
        it['evidence'] = ("desc_v5/appendix times post-9551 (B036 250.3 … B048 307.36–310.82) correct in PDF captions; "
                          "CLOCK_TABLE.md is entirely pre-9551 (13/13 rows, B048 311.06–314.52) and its frame-time / "
                          "shorter-skeleton sentences are wrong (F6/F7) — table must be regenerated, stale banner added")
    if it['id'] == 'noema':
        it['done'] = 0.4
        it['evidence'] = ("NOEMA_CROSSCHECK_v5.md: independent description diffed — 9 agree, 2 partial (B039/B041), "
                          "2 differ in motion (B043/B044, she lacked locked text), 0 contradictions (tally corrected "
                          "2026-12-13, was 8/3/0). Her F1–F8 flags dispositioned in NOEMA_REVIEW_v5_DISPOSITION.md; "
                          "she has NOT read the finished v5 PDF, so this item stays 0.4 until her page/panel verdict")
C['eta_final_est'] = 'after v6 text fixes + rebuild + Noema finished-PDF review (see disposition path to 99)'
C['left'] = [
    "Fix pre-9551 moves text on P2/P6/P7/P8/P10/P11/P18 + appendix P8 times + timeline 251.4→251.1, regenerate CLOCK_TABLE post-9551 (F6/F7), rebuild PDF v6 when no other UPDF render runs, fresh-check changed text pages",
    "Noema's review of the finished PDF (0.6 of the 5-pt cross-check item; route: local unit-04-storyboard-v5.pdf 16 pp sha e628b149556b, or panels_v5 + desc_v5.json)",
    "Comic P7–P9 long arrows greener than frame (0.05 of 15-pt item; without it ceiling is 98.25)",
    "Hadi's last 1%",
    "Not counted in the PDF score (film work): build rows 11151–11201 put P11–P18 into staging; ear/phone check of B036/B038/B044 takes",
]
note = "2026-12-13 row 11572: F1–F8 dispositioned (NOEMA_REVIEW_v5_DISPOSITION.md); honest recompute 95.25→84.4 (description 11/18, clock 0.5, cross-check stays 0.4 — Noema never read the finished PDF). Not 99."
if note not in C.get('changed', []):
    C.setdefault('changed', []).append(note)
json.dump(C, open(os.path.join(H, 'consolidation_v5.json'), 'w'), indent=1, ensure_ascii=False)
score = sum(i['weight'] * i['done'] for i in C['items'])
print('bad panels', bad, 'tally', tally, 'weights', sum(i['weight'] for i in C['items']), 'score', round(score, 2))
