# PDF-SEG-DRAFT v18 review r19 — Ravi, 2026-12-17 manifesto 07:00 worker 4
type: PDF-SEG-DRAFT v18
Review of v18 (readout cards/labels never dropped, carried in axis_labels or
brief_file, dropped readout a reject; trailer @v18) against r18 and owner
resp18, which records both r18 problems still reproducing at v18. Claim lock
job_types/_claims/locks/PDF-SEG-DRAFT.review.v18.lock. Plants:
S=~/workspace/scratch/manifesto07-draft-r19/plants.py extracts all five
deliverable checks verbatim from front matter, substitutes a 3-panel fixture
(pack naming readout [6, 2], purpose and speed; transcript sha pinned), and
runs each check from polish/ as pinned_checks does (shell=True); d2repaired
is the same deliverable-2 command with only panel'?s? rewritten panel.?s?
in the harness, to test the logic the verbatim command never reaches.
step 1: verify claim names the worker, picker claimed the instance, never claim or commit a claim yourself; sound and unchanged.
step 2: skeleton layout of exactly the panel_ids range, verbatim balloons, effect, purpose in panel_brief, axis_labels, brief and prompt files per panel; but the step never mentions readout cards, so the v18 carry rule lives only in output/reviewer text the drafting worker does not execute from.
step 3: seal final commit, FETCH_HEAD readback cmp per target file, submit note with instance and result lines; sound, though seal cannot pass while deliverable 2 is shell-broken.
deliverable 1: planted-fail: python3 $S/plants.py all, d1-dropped-beat d1=1, honest d1=0; contiguous panel range and beat union bound to segments_file and pack header.
deliverable 2: planted-fail: python3 $S/plants.py all, honest verbatim d2=2 (shell syntax, problem 1); quote-repaired logic refuses over-max balloons, chat-window brief and invented purpose, each d2repaired=1, honest d2repaired=0.
deliverable 3: planted-fail: python3 $S/plants.py all, d3-invented-balloon d3=1, honest d3=0 under transcript sha pin plus pdf_checks verbatim.
deliverable 4: planted-fail: python3 $S/plants.py all, d4-prompt-no-text-missing d4=1 and d4-brief-label-missing d4=1, honest d4=0.
deliverable 5: planted-fail: python3 $S/plants.py all, d5-empty-note d5=1, honest d5=0 under container_checks note --keys result.
standards: transcript T1/T2, visual V5/V7, as r18; max_balloons from the injected visual standard at mint, never a free fill.
deps: PDF-SEGMENT and PDF-SEG-CONTEXT produce the segment/context inputs; PDF-PANEL-IMAGE and PDF-SEG-IMAGE consume draft, brief and prompt files, so readout/axis lettering binds on this producing edge.
problem: (1) deliverable 2 check is not a runnable shell command: the trigger regex previous panel'?s? leaves five single quotes in the command, so the python -c string closes at panel', the rest is unquoted shell, and every draft, honest or not, exits 2 with a syntax error instead of 0/1; pinned_checks runs checks shell=True, so no v18 instance can seal or rerun green, and all deliverable-2 logic (balloons, purpose, axis trigger) is masked behind the syntax error; no minted instance file carries this string, so it has never run through seal | planted: python3 $S/plants.py all exit 0, honest line d1=0 d2=2 d3=0 d4=0 d5=0, same fixture d2repaired=0
problem: (2) v18 readout rule is unenforced where the work happens: output, reviewer_method and the calibration done-check say a readout named in the context pack or approved reference is never dropped and omission is a reject, but step 2 mentions readout zero times and no deliverable check mentions readout, so a draft dropping pack readout [6, 2] from axis_labels and brief_file seals on every runnable check; this is the SCORE-U4S1 failure (3/3 readouts dropped) the version was bumped to prevent, left to reviewer sampling alone | planted: python3 $S/plants.py all exit 0, readout-dropped line d1=0 d3=0 d4=0 d5=0 d2repaired=0, step2-readout-mentions 0, deliverable-checks-readout-mentions 0
problem: (3) r18-1 still reproduces at v18 (resp18 agrees): adjacent continuation phrasing never triggers, so 'the established map' and 'local map again' panels with empty axis_labels after a labelled panel pass the repaired deliverable 2, while 'established workshop map' refuses; C082 divergence seals clean in the natural drafter wording | planted: python3 $S/plants.py all exit 0, adj-established-map d2repaired=0, adj-map-again d2repaired=0, nonadj-established-workshop-map d2repaired=1
problem: (4) r18-2 still reproduces at v18 (resp18 agrees): a triggered map returning after an axis-free panel can never seal, because labels must be non-empty and equal to the previous panel's empty list; carried labels and empty labels both refuse, forcing brief rewording or invented labels on the axis-free panel | planted: python3 $S/plants.py all exit 0, return-after-free-labelled d2repaired=1, return-after-free-empty d2repaired=1
verdict: problems
