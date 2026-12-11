# CTX-CODE-B048-W — CODE-WRITE half, beat B048 (row 2091)

WRITE half of split CODE job (parent row 2024). READ half CTX-CODE-B048-R (row 2090, done 14:44) supplied 12 PICTURE claims. This half pastes them verbatim into B048.md as `## PICTURE (from code)` — no new claims, each bullet keeps its file:line cite and src.

Start 14:55:49 EST, end 14:57 EST. json_writes=0.

## Bullets pasted (12, verbatim from CTX-CODE-B048-R)
1. Entry switch: `endframe()` hands the frame to `enter()` once `t >= entry_start`, progress `min(1,(t-entry_start)/entry_duration)` — src: workshop/ending.py:135
2. Camera: level dolly, focal 1480, eye [0,2,0]; Bézier eye path; travel `smooth(p,0,.975)`, look blend `smooth(p,0,.64)` — src: workshop/entry.py:12,17,33-42
3. Base picture: room photo `room-extension.jpg` 1280×720 pano + live tabletop; CRT real mesh `mesh.npz` rasterised over it, contact shadow — src: workshop/entry.py:43-53,111
4. Lighting: `.69+.33·max(0,norm·light)+.095·spec^18`, light dir (−.5,.86,−.41) — src: workshop/entry.py:99-100
5. Glass portal: void inside screen through glass mask; portal alpha ramps over scene t 39.53→41.63 = cut 303.73→305.83 — src: workshop/entry.py:111-115
6. Full void: eye within .15 of glass → all void `void(p,CENTER)`, ~cut 306.9 — src: workshop/entry.py:90
7. Void look: procedural 1280×720, centre (640,360); light weights 2.4/4.7/6.0/4.2/6.5/2.6, ×(1+progress·.35); base BGR (9,7,5) + coeffs (1.72,1.20,.55)·light — src: workshop/void_scene.py:2-3,9,13,23-26
8. The dot: pale-green, r = 2.3+2.65·progress (2.3→4.95 px); glow BGR (123,174,142), disk BGR (193,221,195) — src: workshop/void_scene.py:29,33,35
9. Bracket fades out: `[ size, history, speed, ? ]` visibility falls entry_start−.75→−.13 (scene t 36.08→36.70 = cut 300.28→300.90) — src: workshop/ending.py:131-133
10. Not used in B048: `computer/reveal.py` (48 lines) belongs to B049+, not imported by ending.py/entry.py — src: workshop/ending.py:1-8; computer/reveal.py:1-48
11. Beat note: ChatGPT id '44' "Step through the screen", take [39.56,43.28] — src: workshop/beat_notes.py:24
12. Walkthrough step 6: "When we want to show that difference to get the fourth number we step inside the computer so we zoom in the point in the computer" — src: hadi-chat 2026-12-11 13:52

## Verification (wc -l + sed before pasting; per 14:09/14:11 lessons)
- Line counts: entry.py 134 ✓, void_scene.py 39 ✓, ending.py 145 ✓, beat_notes.py 59 ✓, computer/reveal.py 48 ✓; **timeline.py is 51 lines, not 60 as the R report states** — cited lines 28-29 exist and read correctly (entry_duration=6.0; N=round((entry_start+entry_duration+.90)*30)), so no claim is affected.
- Verified by sed: entry.py:12 (focal=1480), :17 (start_eye [0,2,0]), :33-42 (camera Bézier), :90 (`if dist<.15:return void(p,CENTER)`), :111-115 (portal alpha GaussianBlur σ.48 × (1−.45·(1−smooth(p,.45,.80)))), :43-53 (room-extension.jpg + mesh.npz load); ending.py:131-133 (bracket fade), :135 (entry switch); void_scene.py:2-3,9,13,23-26 (light weights, base loop); beat_notes.py:24 (id '44'); reveal.py 48 lines.
- ⚠ CITE DEFECTS FOR THE REVIEWER (pasted verbatim anyway, per the W brief — reviewer decides):
  - Claim 4 cites entry.py:99-100 for the lighting formula — lines 99-100 are projection code (`points=(line-eye)@axes.T@K.T`); the formula `.69+.33·...` is at **entry.py:109**. Cite is WRONG (off by 10).
  - Claim 7 cites void_scene.py:23-26 for base BGR (9,7,5) — the literal `(9,7,5)` is at **void_scene.py:27**, just outside the cited range.
  - Claim 8 cites void_scene.py:29,33,35 for the dot colours — r formula is at :29 ✓ and disk at :35 ✓, but the colour literals are at **void_scene.py:37** (glow [123,174,142]) and **:38** (disk [193,221,195]), outside the cited lines.
- OPEN items from the R report: OPEN-1 (picture runs past narration) was already in B048.md GAPS as clock.picture-vs-narration (checked) — not duplicated. OPEN-2 (anchor residual +0.31, flash t0 264.20 vs CLOCK.md 300.96) was NOT in GAPS, so it was added as a new GAPS bullet from the R report, unresolved.

## Beat-file edit
- Added `## PICTURE (from code)` (12 bullets) to plans/context/B048.md after ## EVENTS.
- Added OPEN-2 bullet to ## GAPS / OPEN QUESTIONS.
- Added PASSES line for CTX-CODE-B048-W.
- plan_ready stays no (0.5 s event table, CPT concepts, C pass still owed).

STATS new_items=12 sourced_items=12 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Pasted 12 PICTURE bullets verbatim from CTX-CODE-B048-R into B048.md — src: plans/context/reports/CTX-CODE-B048-R.md
2. Claim 4 cite entry.py:99-100 is wrong; lighting formula is at entry.py:109 — src: workshop/entry.py:109 (sed)
3. Claim 7's (9,7,5) literal is at void_scene.py:27, outside cited 23-26 — src: workshop/void_scene.py:27 (sed)
4. Claim 8's colour literals are at void_scene.py:37-38, outside cited :29,33,35 — src: workshop/void_scene.py:37-38 (sed)
5. timeline.py is 51 lines, not 60 as R states; cited 28-29 still valid — src: workshop/timeline.py:28-29 (wc -l + sed)
