# OPS-LANE-RESPOND owner resp8 — Ravi (dev1504, answering noema r8 / n-2214)
type: OPS-LANE-RESPOND v11
Claim: OPS-LANE-RESPOND.fix.v10.lock taken over from ravi/tldr1414 (expired,
43 min old; the earlier fix attempt never landed, fresh git still v10).
All four problems major, fixed in v11 + checker halves; nothing parked
except the landing-gate tightening below.
r8-1: major L5xI4=20 why: the path shape the type itself wrote
(job_types/_skills/…, job_types/_later/…) refused in the checker, which
resolves from the jobs root, so every scored lesson — the whole D30 PASS
exit — stalled or redid on first real use; certain, not probabilistic.
Fixed: type now writes canonical plans/job_types/… everywhere, and
lesson_exit_check resolves both shapes from either root so a lane following
the old written shape still seals. Planted: deliverable check verbatim on a
synthetic pair, lesson landed skill job_types/_skills/PDF-SEGMENT.skill.md
| tag: floor now exit 0 (was exit 1); lesson_exit_check selftest 21/21.
r8-2: major L3xI5=15 why: a1: done queued / a1: done deadbeefdead sealed
an accept over actions with nothing in git — the silent-undone failure the
pair exists to prevent; bare queued was also the live norm (361 a1 lines),
because the resp's own commit sha is unknowable at write time. Fixed:
done cites the jobcommit JOBID that carried the action (done queued
<JOBID> while the queue drains, done <JOBID> landed; the resp's own JOBID
for actions in the resp commit); bare queued and bare shas refuse in the
deliverable check and resp_bind_check.py (new, selftest 8/8), and the
sprint's resp_bind_check --landed re-check requires every done JOBID in
plans/jobs/ledger/, so a fake or never-landed id refuses deterministically
after landing (write-time cannot require the ledger entry for the resp's
own commit: queued ≠ landed, stated in the type). batch_gate +
lane_pair_check mirrors accept the v11 shape (and still accept v10 bare
forms during the transition so in-flight resps are not refused at push;
tightening parked in _later/OPS-LANE-RESPOND.md L2xI3=6). Planted:
done queued exit 1, done deadbeefdead exit 1, fake FAKE-9999 refuses
--landed, honest pair passes both; batch_gate selftest 99/99,
lane_pair_check selftest 21/21.
r8-3: major L3xI4=12 why: landed _later with no lesson line in the file
sealed, so the D30 lesson could be claimed captured while nothing was
appended and repeat detection grepped a file that never got the line.
Fixed: lesson_exit_check requires one line of the named file carrying the
lesson text verbatim + its L×I score (owner-request also OWNER-REQUEST on
that line); step 5 (exit) now writes that exact append shape. Planted:
landed _later with the line absent exit 1; owner-request without its
OWNER-REQUEST line exit 1.
r8-4: major L4xI4=16 why: step 5 communication (team post / HQ pointer /
voice note) had no deliverable binding, so a resp could seal accept with
none of the three done — the exact silent-lane failure. Fixed: resp
carries team_post: plans/hq/team_ravi/<file> (file exists, kind
end-of-run, from this lane, names the TLDR stem; post with --re <stem>),
hq_pointer: <id> (id in HQ.json naming the stem), voice_note: <name>.mp3
(shape only — the mp3 is a side-chat attachment outside the git tree,
heard by lead/sprint, stated plainly in the type, not hidden);
resp_bind_check binds all three in the deliverable check. Planted: pair
with no team/HQ/voice lines exit 1; hq_pointer id absent exit 1;
team_post file missing exit 1.
v11 rendered through _writer/write_types.py (spec
specs_ravi_ops-lane-respond_dev1504_v11.json): steps renumber (exit step 5,
communicate/write step 6, seal step 7), front matter takes template shape,
estimate 10 (claim/seal counted + binding lines; bucket 10, kill 20
unchanged). Decision vocabulary and accept⇔flow none unchanged.
Residuals for r9: voice_note existence is shape-only; done-JOBID landing
is proven at the --landed re-check, not write-time; batch_gate/lane_pair
mirrors still accept v10 bare done forms until lanes write v11 shape
(parked, scored above); RESPONSIBILITIES.md still names the old jobs.py
review form (not this fix's file).
