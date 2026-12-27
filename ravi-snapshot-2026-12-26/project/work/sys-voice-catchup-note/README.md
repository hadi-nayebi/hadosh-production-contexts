# SYS-VOICE-CATCHUP-NOTE

Cause: the VOICE rule in drift_check matched a voice note only beside the
reply, so replies sent text-only during a disclosed TTS outage kept firing
after one catch-up voice note covered them, ordering resends of copies.

Fix at source: a structured outage record, ops/voice-outages.json, read by
drift_check.context() into ctx voice_outages and judged by r_voice. Each
record is {id, start, end, disclosed, catchup}, catchup null until sent,
then {t, path, covers_start, covers_end} naming the window it covers. A
text-only reply inside the window is covered only when the catch-up is
later than the reply and its covers window includes the reply. No record,
undisclosed, no catch-up, wrong covers window, or a catch-up before the
reply: the reply still fires. A present-but-malformed record (wrong
container, items not a list, duplicate id, invalid window, catch-up with
no valid time/window/existing audio path, unparseable file) is a named
VOICE finding and covers nothing; an absent file is no records and replies
fire as before. Seeded live with the two covered outages from the register
voice_cause and the current open outage with catchup null, so its replies
keep firing until Ravi records the catch-up.

Known-bad first: probe-before.log, covered in-window replies fired and the
catalogue base failed, while the outside-outage reply fired as it must.
After: from OPS `python3 ~/workspace/projects/section-zero-blender/work/sys-voice-catchup-note/probe.py`
prints PROBE PASS 29/29 including catalogue mutants=101, re-run diff-empty
(probe-rerun.log). Consumer proof: from OPS `python3 test_drift.py` prints
22 rules, 44 cases, ALL PASS (test-drift.log, outage table added); roles
consumer 248/248 PASS (consumers.log). Live census: from OPS
`python3 ~/workspace/projects/section-zero-blender/work/sys-voice-catchup-note/census.py`
prints outage records: 3, with catchup: 2, without catchup: 1, live VOICE
findings: 3 -- the current open outage replies, still firing; the covered
windows no longer fire (census.log).

Named limits: the catch-up path must exist and be audio, but its spoken
content is not judged by the rule -- a catch-up that does not actually
cover the window in words is Ravi's attestation, caught by review, not by
this check (no consumer reads coverage as proof of content; the finding
only stops ordering resends). Recording the outage and filling catchup
stays Ravi's act at disclosure and catch-up time; an unrecorded outage
fires exactly as before, which is the safe direction. Disposition: dropped
with that reason, no owner job.
