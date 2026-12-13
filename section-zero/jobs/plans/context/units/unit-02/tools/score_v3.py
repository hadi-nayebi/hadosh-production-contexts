"""Recompute consolidation_v3.json from evidence (v1 categories and weights, never copied).
usage: score_v3.py <panels confirmed>/<26> <collage pages confirmed>/<pages> <noema 0..1> "<noema evidence>" "<fresh evidence>" """
import json, sys, os
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); C = json.load(open(os.path.join(H, 'consolidation_v2.json')))
c, t = map(int, sys.argv[1].split('/')); cc, ct = map(int, sys.argv[2].split('/')); nd = float(sys.argv[3]); nev = sys.argv[4]; fev = sys.argv[5]
D = json.load(open(os.path.join(H, 'desc_v3.json'))); P = D['panels']
asr = sum(1 for p in P if p.get('clock', '').startswith('ASR')); keep = sum(1 for p in P if p['keepout'])
E = {'frames': (1.0, "groundtruth/v1 p01-p25 + groundtruth/v2 p20a/p21a in-window frames; every panel frame inside its spoken window (unchanged from v2)"),
 'words': (1.0, "balloons lettered by code from TRANSCRIPT_v1.md (LOCKED 19:19 + B019 'by one property' 23:02); v3 word check: 12 beats, 0 defects (B009/B021 hinge parts and the B015 '[restored line]' note excluded)"),
 'fresh_check': (c / t, fev),
 'description': (0.95, f"desc_v3.json: 26 panels, moves 26/26 from our frames, ASR word times {asr}/26, keepouts {keep}/26; P14 = slot (line not recorded, row 8954); P23 window = old 'by size' take until row 10092"),
 'clock': (0.95, f"one clock (groundtruth/CLOCK_TABLE.md, 0 mismatches) + ASR word times on {asr}/26 panels; P14 slot and P23 re-time wait for their takes (8954, 10092)"),
 'comic': (1.0 if c == t else 0.95, "26/26 panels restyled from their own frame (PROMPTS.md) + grade_v2.py; v3 felt_v3.py: plain felt from the frame on P5/P10/P12/P13/P14/P23, P5 galleon + P13 anything labels patched from the frame and re-inked"),
 'collage': (min(1.0, 0.7 + 0.3 * cc / ct), f"v3: the 5 collage pages are now the ONLY comic pages (2x2 repeat removed, Unit 1 v9 layout: collage + timeline page), every comic image appears once; fresh check of collage pages {cc}/{ct} confirmed"),
 'noema': (nd, nev),
 'transcript': (1.0, "Hadi 19:19 EST locked TRANSCRIPT_v1.md; 23:02 EST default fix B019 'by one property' applied"),
 'approval': (0.0, "Hadi's last 1%")}
for it in C['items']: it['done'], it['evidence'] = E[it['id']]
C['version'] = 'v3'; C['score'] = round(sum(it['weight'] * it['done'] for it in C['items']), 1)
C['cover_note'] = f"Visual layer STAMPED by Hadi 23:02 · transcript LOCKED (+B019 fix 23:02) · fresh check {c}/{t} panels, {cc}/{ct} collage pages"
C['eta_final_est'] = "Hadi's last 1% (+ audio rows 8954 / 10092 land in the video separately)"
C['changes_title'] = 'v2 → v3'
C['changes'] = ["Hadi's stamp 23:02: B019 balloon now 'by one property' (default fix; audio owed row 10092, old take still says 'by size').",
 "One set of comic images: v2 showed every panel twice (2x2 pages + collage pages from the same images). v3 keeps only the collage pages, as Unit 1 v9 does, plus one timeline page; the 2x2 pages are gone.",
 "Felt cleaned from the frame on P5/P10/P12/P13/P14/P23: invented specks, P12 dot band and the glow behind boats removed; P5 'galleon' and P13 'anything' labels redrawn from the frame.",
 f"Fresh worker re-checked the changed panels and every collage page: {c}/{t} panels, {cc}/{ct} pages confirmed."]
C['left'] = ["Hadi's last 1% (approve, or name what to change)",
 "Video side, not the PDF: B015 arithmetic line take (row 8954) and B019 'by one property' take (row 10092), then P14/P23 re-timed from their own takes",
 "Noema: cross-check of this PDF (her 6998 description is not on this machine)"]
json.dump(C, open(os.path.join(H, 'consolidation_v3.json'), 'w'), indent=1, ensure_ascii=False); print('score', C['score'])
