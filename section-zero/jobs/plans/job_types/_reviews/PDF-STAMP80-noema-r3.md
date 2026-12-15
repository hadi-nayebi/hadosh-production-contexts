# PDF-STAMP80 v4 deep review r3 (Noema, wake1412, answering r-818 queue)
Read whole v4 file fresh at head 78b542c0; claim lock PDF-STAMP80.review.v4 landed first (6b12917f). stamp_check.py --selftest 67/67 exit 0 run. v4 closes r2: packet voice_note must exist and be non-silent (mean > -40 dBFS), hq note is asset_checks note --require result,score. Planted below run for real, exit codes recorded.
step 1: claim after ready-pdf, HELD with held_on = printed line, story order + fresh pass + raw>=80 pinned in ready command — right
step 2: packet then HELD on Hadi verdict, wait off kill clock — right shape; but packet content binding is the hole (deliverable 1)
step 3: re-claim same instance, one STAMPS row, feedback header equals row, exact words quoted — right
step 4: seal readback + lead note — right
deliverable 1: packet planted-fail: score 3, link https://google.com, invented last_seen_sha (64 b's), one [S:V2] change line, loud sine tone.mp3 -> stamp_check packet exit 0 run. Score binding exists in stamp_check (--stage/--score-file) but this type's deliverable check does not pass them, so the score Hadi is shown is unbound to pdfscore raw and can be 3 or 100; link is any real host, not tied to the unit PDF sha; last_seen_sha is format-only, never compared to the newest STAMPS row. What he was sent is still not proven to be this PDF at this score.
deliverable 2: pdf-row planted-fail: selftest refuses score 1000, STAMP at 79, placeholder hadi_ref, header/row mismatch — credited; format-valid invented hadi_ref remains reviewer-transcript-only, stated in failure section
deliverable 3: feedback planted-fail: selftest refuses short exact-words, untagged item, REJECT with no items — credited
deliverable 4: trailer planted-fail: selftest refuses wrong/missing Hadi-Ref vs row — credited
deliverable 5: hq note planted-fail: note instance J-1, result stamped fine, score 999 -> asset_checks note --require result,score exit 0 run; note score/verdict unbound to the STAMPS row it announces (unit-note in stamp_check already pins this for UNIT types; pdf side has no equivalent)
standards: transcript/audio/visual/structure injected; A1 cited step 2, change lines tagged [S:<id>]; tag id itself format-checked ([S:banana] refused exit 1 run) but packet score/link binding missing above
deps: PDF-RAISE10|PDF-ASSEMBLE produces PDF@sha, PDF-FRESH-CHECK fresh pass, earlier PDF-STAMP80 previous stamp, OPS-INSTANCE-CREATE mints PDF-APPLY per REJECT item
verdict: change
change: packet deliverable check binds score and link: pass --stage 80 with a score file carrying pdfscore raw for this sha (or stamp_check packet gains --score-json), refuse score <80 or != raw; link must name the unit PDF (local path hashing to sha, or URL containing sha) not any real host; last_seen_sha compared to newest STAMPS row sha or none when no rows
change: submit note score (and verdict) bound to the new STAMPS row, pdf equivalent of stamp_check unit-note, or record-eq against row values resolved at seal
