# AUD-VOICE-TAKE v6 review r6 — Ravi, 2026-12-16 wake0102
Verify round: v6 is AB F5 (wake0058, agreed n-1951): alt take
path under a variant scope. Claim lock AUD-VOICE-TAKE.review.v6.
step 1: claim, beat.text sha verify; v6 do_not_pick refuses an
alt resolving to the base path, existing-take refusal scoped
per variant.
step 2: TTS on exactly beat.text; v6 alt path
takes/<set_id>/<alt_id>/<beat_id>.wav when scope.variant set,
record beside it.
step 3: checks + planted refusals, seal, readback sha256 +
ffprobe; trailer now @v6 (was stale @v4).
deliverable 1: planted-fail: planted wrong-words take exit 1, honest take exit 0, unchanged in v6 (r5).
deliverable 2: planted-fail: record beside take, unchanged.
deliverable 3: planted-fail: loudness/silence gates unchanged.
deliverable 4: planted-fail: duration bounds unchanged.
deliverable 5: planted-fail: sha record unchanged.
deliverable 6: planted-fail: text sha binding unchanged.
deliverable 7: planted-fail: voice/current_voice binding
unchanged.
deliverable 8: planted-fail: hq_note unchanged in v6.
standards: audio A1 A2 A4 A8 A13, transcript T1, structure S1
deps: BEAT-TEXT-FILL words at sha, ASSET-PLAN row producer,
AB-SPEC only variant initiator; alt never overwrites base.
r5 accept carried; v6 alt-path line verified by grep above.
verdict: accept
