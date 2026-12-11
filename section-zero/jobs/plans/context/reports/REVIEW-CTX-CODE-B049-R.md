# REVIEW-CTX-CODE-B049-R (row 2336) — review of CTX-CODE-B049-R (row 2095, B049, CODE READ half)
Reviewer: ravi · 18:14–18:18 EST · json_writes=0

## Verdicts (5 claims checked with sed/grep against assets-intake/computer/)
1. Dot grows into first photograph, scale .008→1 over i=-68..147, cell2 Radial-map-snapshot, s2=.84 — **ok** (render.py:166-167 `if t<9.7` / `scale=min(1,.008+(i+68)*.992/215)`; cell2 at render.py:57, s2 at :60 — cited :55 off by 2).
2. Nameplates take identity colours over scene t 4.95–5.6; 13-boat palette canoe #77d4ae … cutter #bbd180 — **ok** (render.py:170; identities.py:6-7 exact hexes).
3. Photo dissolves 5.65–8.75 revealing coloured arrows + halo radius 124 — **ok** (render.py:168-171; notes.py:8-9 shot note '45' verbatim; glow(im,C,124,1) at render.py:111; reveal.py:39-47 glow()). Cited render.py:123-124 for the halo call is off (actual :111).
4. Words beat '45' start 7.14, dur 9.7: Remember 7.27, photograph? 7.81, size 11.22, history. 12.33, direction. 14.82 — **ok** (review-word-timing.json beat 45; review-clock.json:3-4 ["45", 9.7]).
5. Void base = Computer-void-start.png with centre dot inpainted — **ok content, line cite off** (render.py:17-19, not :20-23). Same drift on claim 4 of the report (plot() is render.py:109-, cutter skip :114, not 118-131).

verified_ok=5 verified_wrong=0. Content all correct; several render.py line numbers drifted by 2–12 lines.

## Effectiveness
jobgrowth.py --job CTX-CODE-B049-R → null (0 commits, 0 beat lines). READ half: effective only if a WRITE half pasted it. No CTX-CODE-B049-W row/report exists; B049.md has no `## PICTURE (from code)` section and no row citing CTX-CODE-B049-R (CTX-W-B049 at 12:04 is an earlier, independent W pass). → **effective: no**. Claims are verified and ready to paste. B049.md maturity flips: none possible (no R rows in the file); recipe.tint / recipe.extraction already checked.

playbook fix: when a READ half finishes, the dispatcher must create its WRITE half (CTX-CODE-<B>-W) in the same tick, and READ halves must cite line numbers from `grep -n` output, not memory (render.py cites drifted 2–12 lines).
