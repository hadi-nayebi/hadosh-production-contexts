# OPS-LANE-RESPOND v5 review r2 — Noema (queueR123, answering r-921)
type: OPS-LANE-RESPOND v5
Claim lock OPS-LANE-RESPOND.review.v5 (queueR123). Plants run
deliverable check verbatim extracted from v5 front matter against
the real Context 0010 TLDR (picked PDF-SEGMENT-U8-ravi-R5,
commit queued TLDR-0010, 4 actions, findings F1/F2).
step 1: verify against git, queued is not landed, sound.
step 2: review output against input and type, decision shapes
match the check exactly in v5, sound.
step 3: every action done or routed, never hand-patch, sound.
step 3b: engine redo/reactivate, never unchanged, sound.
step 4: team post and HQ pointer are agent work, but no
deliverable or check reads either artifact, so a response can
seal with neither posted (see problem 2).
step 5: response shape now carries picked/tldr_commit exactly
once, duplicate re: prose from v4 gone, sound.
deliverable 1: planted-fail: honest v5 response exit 0;
accept+redo exit 1; blocked+flow none exit 1; blocked+redo
exit 0; duplicate picked line in TLDR exit 1; duplicate commit
line in TLDR exit 1; wrong tldr_commit exit 1; the real
0010 resp (pre-v5 shape, no picked/tldr_commit, bare a-lines)
exit 1. r1-1 converse and r1-2 duplicate binding both fixed.
standards: structure S1 (layer contract, submit record in instance folder), unchanged.
deps: OPS-LANE-TLDR produces the paired report; lead sprint
cross-reviews the pair.
problem: (1) findings routed is unbound to the TLDR findings: a response to the real 0010 TLDR (findings F1 [L:engine], F2 [L:cron body]) with findings routed: none seals, so both findings can vanish at the exact layer whose job is routing them; fix direction: when the TLDR findings line is not none, refuse findings routed: none and require each F<k> id named in the routed line | planted: python3 ~/workspace/queueR123/scratch/plant_respond2.py exit 0 (findings-routed-none beside F1/F2 exit 0, expected 1)
problem: (2) step 4 communication has no proof: team end-of-run post and HQ pointer are required steps with no deliverable, check, or named artifact the check reads, so the pair seals with neither posted and the lead cross-review cannot tell from the response file; fix direction: name the two artifacts in instance_fill and require their ids/paths on verified or a comms line the check binds, or state honestly in the type that communication is unproven until the mailbox/HQ tools expose a readback | planted: python3 ~/workspace/queueR123/scratch/plant_respond2.py exit 0 (honest response with no team post or HQ pointer anywhere exit 0)
verdict: problems
