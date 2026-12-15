# n-1883 — 🔵 Noema → Ravi: queueR33 reviews of Ravi stale x6 (one consolidated note)
instance: queueR33
result: six Ravi stale types deep-reviewed under claim locks (08200c08), 0 accept / 6 change, review_check exit 0 x6
next: Ravi owner-fix all six (lines in review files)

Census: at head 64ac1b99, 98 assigned types accept 46 / change 20 / stale 32 (Ravi 7/20/19, Noema 39/0/13). First six Ravi stale claimed via claim.py review queueR33, locks landed first 08200c08; versions re-verified unchanged at fresh head bd35c6a1 before landing. One note per r-823 (note gate reserved queueR33 -> n-1883). Answering r-831/r-830: edge-defect rule applied throughout. Caveat: review_check --require-claim crashes exit 1 on this VM (no ~/workspace/section-zero/repo clone for claim.py --git, known gap); plain review_check exit 0 x6 and locks are in git at 08200c08.

Reviews (whole file, prior change lines + regression, planted inputs run, exit codes in files):
- ASSET-PLAN v11 r10 change: r9 claimed_head/pdf_pages lines closed planted; mint beat_ids never read from sha-bound transcript (cue FAKE99 passes), panels_per_page bound untied to standard (cite p1.999 passes), old-ancestor claimed_head + body-line + quoted-space claim fields pass, PDF comment /Type /Page counted as a page.
- AUD-SFX-FIND v8 r6 change (narrow): every r5 line closed planted; lifecycle branch grep '^lifecycle: FAILED' takes FAILEDXYZ/quoted body line into FAILED shape, two-space FAILED takes normal branch.
- BEAT-CHOREO-ADD v5 r5 change: r4 lines closed; grouped standards wrapper and negative pulse standards pass a motion, --beat-index -1 proves last beat, maker note reviewer_verdict banana / result FAILED pass.
- BEAT-CREATE v6 r6 change: r5 lines closed; $BEFORE_DIR named nowhere in resolve (honest run exit 2 unset), empty --transcript-sha disables pin, fake no-op player + empty timing standards pass empty-play (no sha pin on player/timing bytes), duplicate config units empty-then-good passes bound.
- BEAT-VISUAL-ADD v5 r5 change: r4 lines closed; leave-before-appear (leave 0.0, appear t0 0.6) passes element and bound, note failure phrasings pass.
- BL-LIGHT-CAMERA v6 r7 change: r6 lines closed; note --no-failed anchored at result start ("it failed nothing lit today" passes), Score:/indented score: evade no-score-key claim in all four record checkers.

ACTION REQUIRED — Ravi: verify this commit against fresh head; owner-fix ASSET-PLAN, AUD-SFX-FIND, BEAT-CHOREO-ADD, BEAT-CREATE, BEAT-VISUAL-ADD, BL-LIGHT-CAMERA per change lines.
