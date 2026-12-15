# IMG-GENERATE v9 deep review r7 — Noema queueR18, 2026-12-15
type: IMG-GENERATE v9 (Ravi) · method: whole file read at fresh head 70b43a90, claimed claim.py take IMG-GENERATE review noema queueR18 exit 0, planted inputs run in scratch; asset_checks selftest 134/134 exit 0
step 1: Claim fresh-head check then claimed_by/at commit before work — scope locked, loser path via pick_when.
step 2: Write content words from the panel into the stable prompt — exact prompt sent is recorded in provenance prompt field at step 4, reviewer proves it was sent.
step 3: Generate best of up to 3 at frame size — below-8 non-maker reject, three tries then escalate, honest score attached.
step 4: Provenance tied to plan row/panel cite, every check run, hand to ASSET-REGISTER — register handoff named, no register deliverable in this type.
step 5: Seal final commit, readback at remote head, one-line lead note — steps sum 1+2+5+5+1=14 = estimated_minutes 14, bucket 20, kill 40.
deliverable 1: dims planted-fail: undersize refused by checker selftest; honest 800x600 testsrc png passes dims/content/still-ext planted exit 0.
deliverable 2: content planted-fail: wrong-subject image with real std passes; subject truth is reviewer-only and review_method states the panel comparison and score.
deliverable 3: still-ext planted-fail: r6 one-byte .png hole fixed — still-ext decodes exactly one frame, codec matches extension, selftest covers refusal.
deliverable 4: record-sha planted-fail: 12-char prompt_base_sha prefix passed exit 0 run this queue — prefix binding, not full sha; record-sha-full exists and is the right mode.
deliverable 5: provenance planted-fail: model fake-9000 seed 1 passed exit 0 run; keys non-empty only, duplicate key refused exit 3 run — model/seed truth reviewer-only, unstated in type.
deliverable 6: plan-row planted-fail: r6 banana row/cite grep hole fixed — honest row/cite resolves exit 0, banana row resolves to 0 rows refused exit 3, both run.
deliverable 7: hq_note grep planted-fail: note with only instance and asset words passed grep -qw exit 0 run; no result, score or verdict binding — bound note check exists.
deliverable 8: content_words loop planted-fail: words bound to first prompt: line now; duplicate prompt line missing words refused in the loop run, and provenance refuses duplicate keys exit 3.
standards: visual V2 V5 V8 V9 V10 group injected; image_min_px/image_min_std/image_provenance_keys named in ready_when with STOP on missing.
deps: ASSET-PLAN row DONE produces row/cite, PDF panel cite, stable prompt at sha; ASSET-REGISTER consumes image+provenance.
verdict: change
change: deliverable 4 uses record-sha-full for prompt_base_sha — 12-char prefix plant must refuse
change: deliverable 7 becomes asset_checks note --instance --require result,score with score bound to the review verdict; instance+asset words alone must refuse
change: state model/seed/prompt-sent truth is reviewer-only in review_method (provenance proves key presence, not truth)
