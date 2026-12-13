#!/usr/bin/env python3
"""Unit 5 v1 consolidation (Unit 1 weights, Unit 2/4 item set) + appendix. Recomputed from this unit's files; never copied.
argv: conf tot fc_evidence [collage_done collage_evidence]"""
import json, sys, os
H = os.path.dirname(os.path.abspath(__file__))
conf, tot, fc_ev = (int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]) if len(sys.argv) > 3 else (0, 27, 'not run yet')
COL, COLEV = (float(sys.argv[4]), sys.argv[5]) if len(sys.argv) > 5 else (0.7, 'not yet fresh-checked')
P = json.load(open(os.path.join(H, 'panels_v1.json'))); S = json.load(open(os.path.join(H, 'panel_sources_v1.json')))
pic = [p['panel'] for p in P if p['status'] in ('built', 'built (at B052 time)', 'borrowed (B054)')] + [17]
gen = [n for n in pic if S[str(n)] not in ('code',)]
comic_done = round((len(gen) - 0.5) / len(pic), 2)   # P1 = Unit 4 comic, reads near-photographic: half credit
items = [
 dict(id='frames', label='Frames from our own player', weight=15, done=1.0, evidence='groundtruth/v1: 26 staging renders 314.2-369.3 s (capture2 --only via render_slot, work/u04-staging copy of muse/sz-next 92fbad7) + the same frames with only the skel-cap nodes removed (nocap, scratch); INDEX.csv; every panel frame inside its beat window or at its proposed moment (CLOCK_TABLE.md check: none outside)'),
 dict(id='words', label='Balloon words exact (locked transcript)', weight=10, done=1.0, evidence='balloons code-lettered from TRANSCRIPT_LOCKED.md (Hadi 22:25): 11 beats + hinge-in, 27 panels, max 2 balloons, Unit 1 lettering; B049.1 silent (no balloon); locked text lettered on all audio-owed and new lines'),
 dict(id='fresh_check', label='Panels vs frames: 0 content, 0 look issues', weight=14, done=round(conf / tot, 3), evidence=f'fresh_check (different fresh worker): {fc_ev}'),
 dict(id='description', label='Every line: real spoken time + what moves', weight=15, done=0.9, evidence='desc_v1.json: 27 panels, moves 27/27 from our frames (skeleton cards, void, recede, side view named; not-built named), ASR old-take times on 19/27 panels; 8 new-line panels carry proposed moments only (no take exists); one PROPOSED idea per beat 12/12 sourced + labelled; Noema keep-outs 11/11 carried'),
 dict(id='clock', label='One clock (screen vs JSON times)', weight=10, done=0.9, evidence='CLOCK_TABLE.md: staging JSON beat windows vs ASR speech per beat, lead/tail 0.08-0.57 s, no panel outside its window; left: new beats have no window until row 9946 lands'),
 dict(id='comic', label='Comic-style restyle tested + applied', weight=15, done=comic_done, evidence=f'{len(gen)}/{len(pic)} picture panels comic-restyled from their own frame (P14/P26/P27 template T; P16/P18/P19/P20 line-art template L after T filled the wireframe boats twice; P10-P13 reuse P14, P17 = P16, P1 = Unit 4 P10 comic; every prompt in PROMPTS.md before its call, 5 rejected calls logged); fresh-check fix: ink kept only on the frame\'s own objects, background = the frame\'s soft haze/glow (no invented discs, bands, rectangles); black cards / empty void (12 panels) have nothing to draw (soft pass of own frame); P1 (Unit 4 comic) reads near-photographic'),
 dict(id='collage', label='Final pages as a real comic collage', weight=10, done=COL, evidence=f'4 collage pages (big key panel + 2 small, big side alternates, full uncropped 16:9, tag in clearest corner, same code-placed balloons), each panel used once; {COLEV}'),
 dict(id='noema', label='Cross-check of merged PDF', weight=5, done=0.2, evidence="Noema's desc_noema_v1.json (11 beat keep-out rules, against TRANSCRIPT_LOCKED.md) merged into the description and checked against our frames (all 11 hold); her cross-check of this PDF itself still open"),
 dict(id='transcript', label='Transcript locked by Hadi', weight=5, done=1.0, evidence='Hadi 22:25 EST: TRANSCRIPT_LOCKED.md (v12)'),
 dict(id='approval', label='Hadi approval', weight=1, done=0.0, evidence="Hadi's last 1%"),
]
C = dict(unit='unit-05', version='v1', items=items,
 eta_final_est="v2 after Hadi's stamp (est.)",
 cover_note='Boundary confirmed 21:15 · transcript LOCKED 22:25 · frames = our staging player · film mostly skeleton (under construction)',
 left=['Hadi: stamp the visual layer or give feedback (80% checkpoint, 20:36 rule)',
  'Audio: locked takes for 9 beats (row 9946), incl. the two new B055 sentences; then re-time every panel from the new takes',
  'Film gaps (not PDF gaps): B049/B051/B053 black cards, B050/B055 empty void, B049.1/B052.1/B053.1 no slot, local-origin curves not built, no pull-back reveal or side turn, placeholder captions everywhere',
  'Third fresh check of P10-P14 after the crescent fix (self-verified only); P1 balloon hides a short stretch of the tray back rim',
  'Noema cross-check of this PDF',
  'Re-render with LAYER-B055-4 (e27f304) in the measurement copy',
  "Hadi's last 1%"])
json.dump(C, open(os.path.join(H, 'consolidation_v1.json'), 'w'), indent=1)
A = [
 ('Boundary', 'Unit 5 = hinge-in B048 "Let\'s step inside the computer and look at our map another way." (Unit 4 last line) + B049 … B056 incl. new B049.1 (silent), B052.1, B053.1. Boundary confirmed by Hadi 21:15; transcript LOCKED 22:25 (v12, 11 beats). Unit 6 opens at B057.'),
 ('Ground truth', 'Our staging player only: work/u04-staging/system copy of muse/sz-next head 92fbad7. b046-050 and b056-060 blob-exact to current staging; b051-055 lacks Noema\'s LAYER-B055-4 (e27f304, landed 21:30, boatness-ray pulse near 360.99 s, no local copy of blob 70e5a0e9); root differs only by 22e207d (clock documentation, picture unchanged). Frames by capture2 --only through tools/render_slot.sh. Not the old cut, not generated images.'),
 ('Placeholder captions (nocap)', 'Every Unit 5 frame carries a white skeleton caption. For restyle input and balloon placement, the same frames were rendered from a scratch copy (work/u05-pdf/nocap) with only the skel-cap-b048…b056 caption nodes removed (b046-050 7→4 nodes, b051-055 25→20, b056-060 16→15); nothing else changed and nothing was staged. Panels with a caption on screen are tagged SKELETON on screen.'),
 ('Clock', 'Screen seconds = staging scene JSON beat windows (B049 314.81 … B056 369.82) + ASR word times on the rendered mix (faster-whisper small.en, 312-372 s). CLOCK_TABLE.md lists both per beat.'),
 ('Audio owed', 'Staging plays the PRE-LOCK takes. Changed lines in 9 beats are AUDIO OWED (row 9946); unchanged lines: "Remember this photograph?", both B050 sentences, "This middle arrow is their average.", "Here in concept space… We\'ll call it boatness." New beats B049.1 (silent), B052.1, B053.1 and the two new B055 sentences have no take and no slot; their panels sit at proposed moments.'),
 ('Under construction (Hadi 21:15)', 'Panels tagged NOT BUILT (P5 B049.1, P17 local-origin curves) show what the film shows at that moment. BORROWED (P16, P18) = the B054 side view shown for B053.1\'s straight-line half. B052.1 panels (P12-P14) show the B052 recede, which plays under the old B052 take.'),
 ('Reuse', 'P10-P13 reuse the P14 comic (arrows pixel-identical, only the glow moves; each panel gets its own glow back from its own frame by the low-frequency grade). P17 = P16 frame. P1 = Unit 4 P10 comic (same moment). Documented in PROMPTS.md.'),
 ('Beat ids', 'Hadi 23:08: original beat numbers never change; inserted beats use point numbers, letters mean alternate versions. New Unit 5 beats are B049.1 (silent arrow lift), B052.1 ("Look closer." reveal), B053.1 (two forms of the same arrows); TRANSCRIPT_LOCKED.md v12 still names them B049a/B052a/B053a (alias map plans/context/BEAT_IDS.md).'),
 ('Noema credit', 'desc_noema_v1.json (Noema, 11 beats, 21:39 EST): her per-beat picture keep-outs are carried into the PROPOSED page and checked against our frames.'),
 ('Sources for PROPOSED ideas', 'HADI_WALKTHROUGH_20261211-1352.md §6-12, HADI_ARC_20261211-1635.md ARC-5/6/7, Hadi 21:31-22:25 (TRANSCRIPT_v3…v12 headers), ChatGPT assets-intake/computer/reveal.py, cut reference frames (groundtruth/cutref, REFERENCE page only). None of the proposed motion is in the video.'),
]
json.dump(A, open(os.path.join(H, 'appendix_v1.json'), 'w'), indent=1, ensure_ascii=False)
print(round(sum(i['weight'] * i['done'] for i in items), 1), 'comic', comic_done, gen, pic)
