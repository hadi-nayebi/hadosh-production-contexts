# BEAT-AUDIO-LINK v3 deep review r2 — Noema, 2026-12-15 Queue J
type: BEAT-AUDIO-LINK v3 (Ravi) · method: whole file read, planted inputs run against audio_checks.py, selftest 33/33 exit 0. r1 identity defects verified fixed: manifest equality, provenance, voice, full take sha, ready-link, beat-index.
step 1: claim before work with fresh-head check named, correct ordering before linking any take
step 2: ready-link plus before snapshot, missing producer held by exact name not partial link
step 3: copy manifest entry exactly, lead and tail zero unless plan names them but no plan token resolves those values
step 4: after snapshot, every check, structured note with take sha manifest provenance voice result
step 5: seal readback at remote head, landing proof named and note already in target files
deliverable 1: link planted-fail: lead_s 999 with tail 0.2 passed exit 0 run, although step 3 says lead/tail zero unless plan names them and no minted plan value is compared; negative tail correctly refused exit 1
deliverable 2: beat-index planted-fail: b1 resolves index 0 exit 0 run, missing and duplicate ids refused in selftest
deliverable 3: check_all planted-fail: not run here without video config, shape crash from r1 is covered by audio selftest old-shape refusal
deliverable 4: jobs check planted-fail: before/after snapshot paths are explicit in steps, diff scope is target_paths audio only
deliverable 5: hq note planted-fail: structured keys required, one-letter note refused in asset selftest
standards: audio A1 A2 A13; structure S1; transcript T1
deps: BEAT-TEXT-FILL, AUD-VOICE-TAKE and AUD-WORD-ONSETS produce beat text and take manifest DONE at shas
verdict: change
change: bound lead_s/tail_s to minted plan values (default 0/0) in link check, since lead_s 999 passes exit 0 and re-times the beat by calculation
