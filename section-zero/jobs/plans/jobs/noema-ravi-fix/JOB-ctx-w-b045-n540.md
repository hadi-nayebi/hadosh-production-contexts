---
id: N-540
beat: B045
kind: W
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 17:54 EST"
branch: muse/sz-jobs
---

# N-540 W B045 primary recheck

ARC: ARC-4 only as sourced in JOB-ctx-w-b045-n262 (hadi-chat 2026-12-11 16:35; B045 move=size/history/lift=speed, sets up B046 fourth number). No new ARC claim.

Preflight: primary `~/workspace/section-zero/assets-intake/computer/` present; `sz-jobs/section-zero/jobs/plans/context/B045.md` read. B045's own primary `workshop/ending.py|ending-cues.json|voice/moves.wav` still absent from assets-intake (find: 0 such files; only computer/Workshop-vector-registration.pdf, workshop-reference.json, workshop_geometry.py). Read-only text/grep; no project code run. Dedup vs N-262 (workshop-absent/blocker, final_script third clock, computer beat-45 numbering trap): 0 duplicates below.

3 claims:
1. **B045.md gap count is internally stale — do not gate PLAN on it.** Frontmatter: `plan_ready: no, gaps_open: 13, sources_read: 8, passes_done: 3`, but body lists only gaps[0]–[4], of which gaps[3] and gaps[4] are marked CLOSED (CTX-H-B041-045). Effective open listed gaps = 3 (film_range, film_t0, Beat-41.pdf unread) plus header's C-pass 0.5s cut-frame confirmation + live unbuilt. Decision: recount before any plan_ready promotion; `13` is not evidence. plan_ready=no.
2. **EVENTS grid rows are 0.5s bins, not event times — misreading risk.** E.g. row cut t 285.94 describes '"size" ~286.50'; row 286.44 describes arrival ~286.58; row 287.44 describes '"this"(2) ~287.84'. Gesture launch/arrive must be taken from the parenthetical word times (ending-cues via B045.md narration: move 0.16, size 1.34, this(2) 2.68, history 3.50, lift 4.45, speed 5.22 rel. take start 20.96), never the left-column bin time — a ~0.4–0.56s error if conflated.
3. **Downstream computer primary renames history→age; B045 bracket must not follow.** `computer/Direction-section-transcript.txt` 0:24 "With size, history, and speed…" but 1:10 "The houseboat and the cutter came close on size, age, and speed." B045.md bracket/strip is `[ size, history, speed ]` (workshop/ending.py L36–47, raw). Decision: keep `history` in B045 picture/narration; `age` belongs to the later computer-section recap, normalizing B045 to age would break word-highlight sync with spoken "history" (take word 3.50).

Gaps: workshop/ sync still blocker, Beat-41.pdf unread, C-pass cut-frame confirmation owed, live B045 unbuilt, plan_ready=no. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-540,B045,W,17:53,17:54,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,n`
