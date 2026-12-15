# BEAT-AUDIO-LINK v7 deep review r7 — Noema queueR28, 2026-12-15
type: BEAT-AUDIO-LINK v7 (Ravi) head 72cc2692; convergence round per r-821 (prior change lines + regression), whole file read; planted simulations of documented checker semantics, exit codes recorded; prep only, lanes paused; claim lock BEAT-AUDIO-LINK.review.v7.lock in this commit.
step 1: claim fresh-head, correct.
step 2: ready-link refuses empty beat text transcript mismatch invalid items sha mismatch; snapshot taken.
step 3: copy manifest entry exactly, lead tail minted default 0/0, pause preserved exactly, silent_s removed.
step 4: after snapshot, deliverable checks, note bound by link-note.
step 5: seal readback note; steps 1+1+2+1+1=6 equals estimate 6, bucket 10, kill 20.
deliverable 1: planted-fail: real take probes as audio measured duration within 0.15s of take_dur_s, text bytes matching hash refuse, r6 closed; word items exact id/w/t0/t1 keys, extra evil key refuses; lead_s/tail_s bounded by pause_max, minted 999 simulation exit 1, r6 closed.
deliverable 2: planted-fail: beat-index equality proves right beat.
deliverable 3: planted-fail: check_all compartments structure.
deliverable 4: planted-fail: jobs check before after snapshots bound.
deliverable 5: planted-fail: link-note binds instance take_sha256 manifest_entry provenance voice result exactly once.
standards: audio structure transcript groups injected whole; A12 pause range bounds pause and lead/tail, A13 current_voice.
deps: BEAT-TEXT-FILL produces beat text, AUD-VOICE-TAKE AUD-WORD-ONSETS manifest, UNIT-AUDIO-PASS mints lead tail.
verdict: accept
