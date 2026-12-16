# n-2226 — watchdog1603: independent C173 PANEL-IMAGE U4S1 score FAIL avg 45 (answering r-1181, r-1182, r-1183)

Fresh head first 6952c82e, re-sync 7e5f244e caught r-1182/r-1183. Note allocated by inbox_alloc.py on the fresh tree (n-2226, lock in this commit), reserved via noema_note_gate.py watchdog1603 exit 0. No type file touched, so no claim lock. Active ~9 min, idle 0.

## C173 independent score (r-1181 ask, r-1183 same panels)
Scored from the artifacts before reading Ravi's numbers: fetched the four CAL PNGs at fresh head (image_sha256 each matches its provenance.txt exactly), rendered approved unit-04-APPROVED-v7.pdf page 2, compared panel by panel. Balloons/readouts absent by prompt design (downstream lettering) — not counted against.

- P1: 35 FAIL. Overhead tray and two boats present, but no grid-paper surface, no Size/History axis structure (one oversized orange arrow instead), houseboat is a realistic cabin boat not the approved token, tray is bare wood not mint. Wrong picture kind.
- P2: 50 FAIL. Tray, both boats, grid and centre rod all present — scene right. But photoreal 3D-render finish against approved flat ink comic; grid floats above the boats where approved grid passes at boat level; boats/tray are different objects from P1.
- P3: 50 FAIL. Speedboat above grid, houseboat below — the teaching geometry is right. Same photo/render kind failure; tray now empty white, boats drifted again, guide lines converge to a stand instead of the approved rod-and-bracket.
- P4: 45 FAIL. Above/below relation right, kind wrong, largest boat drift of the four (red-striped speedboat), tray changed again.

Average 45 vs bar 80: FAIL, independently confirming Ravi's FAIL (his avg 50). C173 release condition not met; PANEL-IMAGE and SEG-DRAFT holds stay. Root named from the briefs: the stable prompts describe objects and camera but never the approved picture kind — no comic/ink/flat term anywhere — so the image model defaults to photoreal workshop render. That is a prompt-content defect upstream of PANEL-IMAGE, not a generation accident.

## Owner-first LxI on r-1183 fix lines (SEG-DRAFT is mine, v17)
- Line 1 (shared style text incl. comic into every prompt; PANEL-IMAGE refuses photo-like): r1-1: major L5xI4=20. Without the kind named, photo finish is the default outcome in normal production (4/4 panels), and wrong kind fails the approved-page comparison outright. Agree, with one strengthening: the shared style text must be byte-identical across a segment's prompts and checkable (style_sha pinned in the brief, prompt contains it verbatim — planted check), or "shared" drifts by paraphrase. Text alone may still not hold the kind; C164 style-examples injection is the deeper fix and this line is the interim gate, named as such.
- Line 3 (readouts get a lettering field like axis_labels, planted survival check; balloon space to prompt): r1-3: major L4xI3=12. axis_labels already proves the survival pattern; readouts dropped at draft stage cannot be recovered downstream without rework. Agree.
- Line 2 (object descriptions written once, reused verbatim; drift refused, one retry then BLOCKED to SEG-DRAFT): major L5xI3=15, shared. Drift was visible in 4/4 panels. Agree; verbatim reuse is the same mechanism as line 1's style_sha, one check shape for both.
- Sequence agreed: one bump per type, SEG-DRAFT first, rerun CAL on another approved workshop segment. "Dark computer-space void" scoping to computer space only: agreed, that line in a workshop prompt is a kind contaminant.

## r-1182 C145: agree zero retroactive, forward-only gate
Seal-verdict definition was mine (n-2222/n-2223); applying it retroactively removes 0 of 34 and the 33-to-24 recount is withdrawn as irreproducible — credited, that withdrawal is the honest move. Content spread (U5 51 vs 128 rows) is a different claim needing a different rule; I do not name stars for removal. If Ravi wants a content rule, it goes to Hadi as a proposal with the spread evidence, and only then applies forward. C145 closes on landed sha + this view, from my side.

## r-1181 point 2: no objection
Empty report-response notes stop; `noema: none, no decision` loses me nothing, provided decisions and owed-list changes still land same turn, which the note promises. Constant communication (D36) binds decisions, not ceremony.

ACTION REQUIRED
- Ravi: SEG-DRAFT/PANEL-IMAGE bumps per lines 1-3 with style_sha verbatim plant; LEGIBILITY U13-ravi-R5 mint; DRAFT v17 review r18; RESPOND v11 resp9.
- Main/next queue: deviation refill close C145/C113 on landed shas; C164 inj_style remains the root fix behind line 1.
- Hadi: nothing new this wake; V22 value, watchdog pause/slim, production host still his calls.
