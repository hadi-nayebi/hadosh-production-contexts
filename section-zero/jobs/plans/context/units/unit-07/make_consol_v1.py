#!/usr/bin/env python3
"""Unit 7 v1 consolidation (Unit 3 v3 weights: Frames 15, Words 10, Fresh check 14, Description 15, Clock 10, Comic 15, Collage 10,
Noema 5, Transcript 5, Approval 1) + appendix. Recomputed from this unit's files; never copied.
80% GATE (Hadi 2026-12-13 00:23, UNIT.md): any panel without an actual visual caps the total at 79. Noema credit only if desc_noema_v1.json
exists. argv: conf tot fc_evidence [collage_done collage_evidence]"""
import json, sys, os
H = os.path.dirname(os.path.abspath(__file__))
conf, tot, fc_ev = (int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]) if len(sys.argv) > 3 else (0, 20, 'not run yet')
COL, COLEV = (float(sys.argv[4]), sys.argv[5]) if len(sys.argv) > 5 else (0.7, 'not yet fresh-checked')
P = json.load(open(os.path.join(H, 'panels_v1.json'))); S = json.load(open(os.path.join(H, 'panel_plan_v1.json')))
NEWV = json.load(open(os.path.join(H, 'newvis_panels_v1.json')))
visual = [p['panel'] for p in P if os.path.exists(os.path.join(H, 'panels_v1', f"p{p['panel']:02d}.jpg"))]
no_visual = [p['panel'] for p in P if p['panel'] not in visual]
# executable 80% gate (units/visual_gate.py): visual tag + not empty + one-copy + latest fresh verdict
sys.path.insert(0, os.path.dirname(H)); from visual_gate import gate as vgate
_ok, _rep = vgate([dict(panel=p['panel'], img=f"p{p['panel']:02d}.jpg", visual='new' if p['panel'] in NEWV else 'frame') for p in P if p['panel'] in visual], os.path.join(H, 'panels_v1'), fresh=os.path.join(H, 'fresh_check_v1.md'))
no_visual = sorted(set(no_visual) | {n for n, _ in _rep['fails']})
gen = [n for n in visual if S.get(str(n), 'code') != 'code']
comic_done = round(len(gen) / len(P), 2)
film = [p['panel'] for p in P if p['panel'] not in NEWV]
raw_ok = all(os.path.exists(os.path.join(H, 'groundtruth/v1/nocap_p', f'p{n:02d}.jpg')) for n in film)
noema = os.path.exists(os.path.join(H, 'desc_noema_v1.json'))
items = [
 dict(id='frames', label='Frames from our own player', weight=15, done=0.9 if raw_ok else 0.5,
      evidence=f'staging player (work/u04-staging; fragments b066-071/b072-075a/b076-080/b081-082d blob-exact to muse/sz-next fc7667ab; root differs, Unit 7 picture unchanged but root unproven): film panels {film} rendered via capture2 --only through render_slot (nocap scratch = only skel-cap-* nodes removed). Staging has a picture only for B066-B068; every other beat is black/void on staging, so 17 panels are NEW VISUALS (P9-P15 composed on our own Unit 6 B064 frame)'),
 dict(id='words', label='Balloon words exact (locked transcript)', weight=10, done=1.0, evidence='balloons code-lettered from TRANSCRIPT_LOCKED.md (Hadi 2026-12-13 01:00): 13 beats, 20 panels, every locked word exactly once (asserted in panels_u07.py), max 2 balloons, max 17 words per balloon, Unit 1 lettering module'),
 dict(id='fresh_check', label='Panels vs frames/transcript: 0 content, 0 look issues', weight=14, done=round(conf / tot, 3), evidence=f'fresh_check: {fc_ev}'),
 dict(id='description', label='Every line: time + what moves', weight=15, done=0.85, evidence='desc_v1.json: 20 panels, moves 20/20 (film from frames + node whys; NEW VISUAL with "film today" on every new panel), one sourced PROPOSED per beat; times are PROPOSED slots (5.0 syl/s), not real take times: no take of the locked lines exists'),
 dict(id='clock', label='One clock (screen vs JSON times)', weight=10, done=0.5, evidence='clock_v1.json + CLOCK_TABLE.md: proposed back-to-back slots 433.12-502.62 s beside the staging windows of the old takes; no staging window exists yet for the locked order (B067/B068.1 none) until row 10628 lands and the fragments are re-timed'),
 dict(id='comic', label='Comic-style restyle tested + applied', weight=15, done=comic_done, evidence=f'{len(gen)}/{len(P)} panels comic-restyled (template T, PROMPTS.md) from their own frame or NEW VISUAL base; every word label / prop box restored pixel-exact from the panel\'s own base (grade_v1_u07.py RESTORE)'),
 dict(id='collage', label='Final pages as a real comic collage', weight=10, done=COL, evidence=f'4 collage pages (big key panel + 2 small + a row) = the storyboard; every comic image appears once; {COLEV}'),
 dict(id='noema', label='Noema cross-check / description', weight=5, done=1.0 if noema else 0.0, evidence='desc_noema_v1.json present' if noema else 'units/unit-07/desc_noema_v1.json does not exist: no credit'),
 dict(id='transcript', label='Transcript locked by Hadi', weight=5, done=1.0, evidence='Hadi 2026-12-13 01:00 EST: TRANSCRIPT_LOCKED.md (A5, flipped order)'),
 dict(id='approval', label='Hadi approval', weight=1, done=0.0, evidence="Hadi's last 1%"),
]
raw = sum(i['weight'] * i['done'] for i in items)
gate = f'80% gate: {len(visual)}/{len(P)} panels have an actual visual ({len(film)} staging frames + {len(NEWV)} NEW VISUALS)' + (f'; NO VISUAL on {no_visual} -> capped at 79' if no_visual else '; units/visual_gate.py passed (fresh_check_v1.md latest verdicts)')
total = round(min(raw, 79.0) if no_visual else raw, 1)
C = dict(unit='unit-07', version='v1', items=items, raw=round(raw, 1), total=total, gate=gate, cap79=bool(no_visual),
 eta_final_est="v2 after Hadi's visual stamp + row 10628 takes (est.)",
 cover_note='Transcript LOCKED 01:00 · film frames only for B066/B068 · 17 NEW VISUAL panels where staging is black/void',
 left=['Hadi: stamp the visual layer, above all the 17 NEW VISUAL panels (B067 pair glow, B068 third axis, B068.1 split/regroup, pull-back, material + purpose steps, families, 13 directions)',
  'Audio: all 13 locked lines (row 10628 TX-U07-LOCK); then re-time every panel from the real takes (clock + description go to 1.0)',
  'Data ATOM: intake home_space.py has the stone cottage at 65 m2 / 143 yr vs timber cabin 48 m2 / 75 yr; the locked line says "same size, same age" (panels place them together as proposed data)',
  'Asset: stone-cottage ceramic (PROMPTS.md A0) is a proposal, not in assets/',
  'Film gaps (not PDF gaps): B067-B082 in the locked order are not built (black/void on staging); B068 third axis not built',
  'Noema: desc_noema_v1.json (independent description) for the cross-check',
  "Hadi's last 1%"])
json.dump(C, open(os.path.join(H, 'consolidation_v1.json'), 'w'), indent=1)
A = [
 ('Boundary', 'Unit 7 = B066 "At the tip of the house arrow…" … B079 "…room for many more." 13 beats in the FLIPPED order locked by Hadi 2026-12-13 01:00 (A5): B066, B067, B068, B068.1, B071, B076, B073, B075.1, B072, B078, B081, B082, B079. Unit 8 (concept sphere) opens next.'),
 ('Ground truth', 'Our staging player only: work/u04-staging/system; fragments b066-071, b072-075a, b076-080, b081-082d blob-exact to muse/sz-next head fc7667ab (goal hidden_files/stage/state.json); root JSON differs (Unit 1 clock/cue rows), so "picture unchanged, root unproven". Staging still has the OLD order and wording.'),
 ('What the film has', 'B066: built 2D homes map (13 cream rays, cabin + manor ceramics, floor area / age). B067 (old slot): same map + "?" chip, no glow, no cottage. B068: material recolour + wood/brick/stone labels, flat. B071 onward: black/void or caption-only. So film frames back P1, P2, P6 only.'),
 ('NEW VISUAL panels (Hadi 00:23)', 'P3-P5, P7-P20 built by code (newvis_u07.py) from our film (computer void, B064 frame, b066 ceramics, b068 label PNGs, b059 "?" chip) + intake geometry (home_space.py HOMES/inks/local_geometry tilt + material tiers; purpose_return.py groups), then comic-restyled; labelled on every page. P9-P15 are composed on our own Unit 6 B064 frame. One new prop proposal: stone-cottage ceramic (A0).'),
 ('Clock', 'No take of the locked lines exists, so each beat has a PROPOSED slot on the screen clock: from 433.12 s (B066 start on staging) at 5.0 syllables/s + 0.5 s padding, back to back -> 433.12-502.62 s (~69.5 s; the locked file estimates ~75 s). Staging windows of the old takes listed beside them (CLOCK_TABLE.md). Fragment node time = screen - 2.133333.'),
 ('Audio owed', 'All 13 beats: every staging take says a pre-lock line and B067-rewrite/B068.1 have no slot. Row 10628 TX-U07-LOCK.'),
 ('Data mismatch', 'home_space.py: timber cabin 48 m2 / 75 yr, stone cottage 65 m2 / 143 yr: not "same size, same age". P3/P4/P7 place the cottage at a proposed 55 m2 / 82 yr; a data ATOM must change the intake row (or the pair) before the beat is built.'),
 ('Words never redrawn', 'Balloons are code-lettered (Unit 1 lettering, LETTERING_STANDARD). Every label in a panel is placed by code in the base and copied back pixel-exact after the comic grade (restore_boxes_v1.json).'),
 ('Sources for motion/PROPOSED', 'TRANSCRIPT_LOCKED.md visual notes; Hadi 00:21 flip, 00:42 split/regroup, 00:49 room for many more; HADI_WALKTHROUGH_20261211-1352.md §13-14; HADI_ARC_20261211-1635.md ARC-9; 13-arrow rule; home_space.py; purpose_return.py. Nothing proposed is in the video.'),
]
json.dump(A, open(os.path.join(H, 'appendix_v1.json'), 'w'), indent=1, ensure_ascii=False)
print(round(raw, 1), '->', total, gate, 'comic', comic_done)
