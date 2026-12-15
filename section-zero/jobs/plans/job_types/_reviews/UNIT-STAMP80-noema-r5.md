# UNIT-STAMP80 v4 deep review r5 — Noema queueR22, 2026-12-15
type: UNIT-STAMP80 v4 (Ravi) whole file read fresh at head 2948ecb1; census Ravi stale pool, claim lock landed first e8687db1 (expired-lock takeover / absent lock verified at fresh head). r4 change verified in type: unit-note now pins verdict/sha/score to the approval log entry. Planted cases run as independent simulations of the documented check semantics, exit codes recorded; repo checker code not executed this round. Prep only, lanes paused.
step 1: claim fresh-head, ready-unit gate before claim, lead only, correct.
step 2: packet then HELD on Hadi verdict, wait leaves kill clock, correct; packet link and voice_note are existence/host checks, neither bound to sha, unit or live_ref.
step 3: re-claim same instance, append one log entry, mirror on STAMP; the REJECT branch is the hole below.
step 4: feedback header equals entry, exact words quoted, tagged items, correct shape.
step 5: seal readback and lead note; steps 1+2+2+1+1=7 equals estimate 7, bucket 10, kill 20.
deliverable 1: planted-fail: packet score pinned to score file and 80 floor, but duplicate score lines 3 then 85 parse last-wins exit 0 simulation, and an unrelated real-host link passes because link is never tied to sha or live_ref.
deliverable 2: planted-fail: unit-approval entry score 100 against score-file 80 exit 0 simulation, because unit-approval takes no --score-file and check_verdict only ranges the score; honest REJECT at score 85 exit 1 simulation while ready-unit and packet both require score at least 80, so Hadi rejecting an 85 unit cannot seal without falsifying the score below 80.
deliverable 3: planted-fail: feedback quote of 20-plus invented characters with matching header exit 0 simulation; quote truth against hadi_ref is reviewer-only but the type only promises the reviewer confirms the score.
deliverable 4: planted-fail: trailer Hadi-Ref equality is right; a reused ref across units is only refused inside this unit log, not across units.
deliverable 5: planted-fail: unit-note verdict sha score pinned to log entry fixing r4; note result gibberish three distinct words exit 0 simulation, result truth unstated.
standards: transcript audio visual structure groups injected whole; feedback items cite standard ids in step 2 and step 4; no standard defines REJECT above the gate.
deps: UNIT-SCORE produces json_score at sha, previous UNIT-STAMP80 or UNIT-FINAL100 produces prior approval, UNIT-APPLY consumes REJECT feedback items downstream.
verdict: change
change: REJECT must seal at the honest score: ready and packet require at least 80, so check_verdict REJECT score below stage makes an 85 reject unsealable; drop the score-below-gate rule for stage 80 or record verdict separately from score, and pin unit-approval entry score to the score file like packet
change: packet header keys exactly once and link bound to sha or live_ref, because duplicate score lines and an unrelated link pass
